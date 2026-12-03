from pathlib import Path
import py_compile
import subprocess
import sys

ROOT = Path(__file__).resolve().parent

FILES = {
    "ring_core/memory_pin_policy.py": (
        "MAX_PINNED_DEFAULT = 25\n\n\n"
        "def select_effective_pins(memories: list[dict], room_id: str | None = None, limit: int = MAX_PINNED_DEFAULT) -> list[dict]:\n"
        "    safe_limit = max(1, int(limit))\n"
        "    out: list[dict] = []\n"
        "    for m in reversed(memories):\n"
        "        if m.get(\"superseded_by_id\"):\n"
        "            continue\n"
        "        if room_id and m.get(\"room_id\") != room_id:\n"
        "            continue\n"
        "        if m.get(\"pinned\"):\n"
        "            out.append(dict(m))\n"
        "            if len(out) >= safe_limit:\n"
        "                break\n"
        "    out.reverse()\n"
        "    return out\n"
    ),
    "ring_core/memory_diff.py": (
        "def diff_memory_lists(before: list[dict], after: list[dict]) -> dict:\n"
        "    before_ids = {m.get(\"memory_id\") for m in before if m.get(\"memory_id\")}\n"
        "    after_ids = {m.get(\"memory_id\") for m in after if m.get(\"memory_id\")}\n"
        "    added = [dict(m) for m in after if m.get(\"memory_id\") and m.get(\"memory_id\") not in before_ids]\n"
        "    removed_ids = sorted(x for x in (before_ids - after_ids) if x)\n"
        "    return {\n"
        "        \"added_count\": len(added),\n"
        "        \"removed_count\": len(removed_ids),\n"
        "        \"added\": added,\n"
        "        \"removed_ids\": removed_ids,\n"
        "    }\n"
    ),
    "ring_core/room_registry.py": (
        "from ring_core.models import utc_now_iso\n\n\n"
        "def discover_rooms(messages: list[dict], memories: list[dict], projects: list[dict]) -> list[dict]:\n"
        "    room_ids: set[str] = {\"main-ring\"}\n"
        "    for seq in (messages, memories, projects):\n"
        "        for item in seq:\n"
        "            rid = item.get(\"room_id\")\n"
        "            if isinstance(rid, str) and rid.strip():\n"
        "                room_ids.add(rid.strip())\n"
        "    rows: list[dict] = []\n"
        "    for rid in sorted(room_ids):\n"
        "        rows.append({\n"
        "            \"room_id\": rid,\n"
        "            \"messages\": sum(1 for m in messages if m.get(\"room_id\") == rid),\n"
        "            \"memories\": sum(1 for x in memories if x.get(\"room_id\") == rid and not x.get(\"superseded_by_id\")),\n"
        "            \"projects\": sum(1 for p in projects if p.get(\"room_id\") == rid),\n"
        "            \"scanned_at\": utc_now_iso(),\n"
        "        })\n"
        "    return rows\n"
    ),
    "ring_core/artifact_index.py": (
        "from collections import Counter\n\n\n"
        "def summarize_artifacts(artifacts: dict[str, dict]) -> dict:\n"
        "    by_uploader: Counter[str] = Counter()\n"
        "    by_project: Counter[str] = Counter()\n"
        "    total_bytes = 0\n"
        "    for _, art in artifacts.items():\n"
        "        total_bytes += int(art.get(\"size_bytes\") or 0)\n"
        "        by_uploader[str(art.get(\"uploaded_by\") or \"unknown\")] += 1\n"
        "        proj = art.get(\"project_id\") or \"__unassigned__\"\n"
        "        by_project[str(proj)] += 1\n"
        "    return {\n"
        "        \"count\": len(artifacts),\n"
        "        \"total_bytes\": total_bytes,\n"
        "        \"by_uploader\": dict(by_uploader),\n"
        "        \"by_project\": dict(by_project),\n"
        "    }\n"
    ),
    "ring_core/command_log.py": (
        "import json\n"
        "from pathlib import Path\n\n\n"
        "def append_cli_audit(log_path: Path, command_name: str, target_url: str, status: str) -> None:\n"
        "    log_path.parent.mkdir(parents=True, exist_ok=True)\n"
        "    entry = {\n"
        "        \"command\": command_name,\n"
        "        \"target_url\": target_url,\n"
        "        \"status\": status,\n"
        "    }\n"
        "    with log_path.open(\"a\", encoding=\"utf-8\") as fh:\n"
        "        fh.write(json.dumps(entry, ensure_ascii=False) + \"\\n\")\n"
    ),
    "ops/list_rooms.py": (
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.room_registry import discover_rooms\n\n\n"
        "def main() -> None:\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    data = json.loads(state_file.read_text(encoding=\"utf-8\")) if state_file.exists() else {}\n"
        "    rooms = discover_rooms(\n"
        "        data.get(\"messages\") or [],\n"
        "        data.get(\"memories\") or [],\n"
        "        list((data.get(\"projects\") or {}).values()),\n"
        "    )\n"
        "    print(json.dumps(rooms, indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/artifact_report.py": (
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.artifact_index import summarize_artifacts\n\n\n"
        "def main() -> None:\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    data = json.loads(state_file.read_text(encoding=\"utf-8\")) if state_file.exists() else {}\n"
        "    print(json.dumps(summarize_artifacts(data.get(\"artifacts\") or {}), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/compact_room.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.checkpoint_builder import compose_checkpoint_summary\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"Preview a room memory checkpoint summary\")\n"
        "    parser.add_argument(\"--room\", default=\"main-ring\")\n"
        "    parser.add_argument(\"--thread\", default=None)\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    data = json.loads(state_file.read_text(encoding=\"utf-8\")) if state_file.exists() else {}\n"
        "    summary = compose_checkpoint_summary(\n"
        "        room_id=args.room,\n"
        "        memories=data.get(\"memories\") or [],\n"
        "        thread_id=args.thread,\n"
        "    )\n"
        "    print(summary)\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "docs/PERSISTENCE_GUARANTEES.md": (
        "# Smackdown Ring Persistence Guarantees\n\n"
        "- **Write-Ahead Event Log (`ring_journal.jsonl`)**: Appends every mutation before/alongside snapshot updates.\n"
        "- **Atomic Snapshot + SHA-256 (`ring_state.json` + `ring_state.sha256`)**: Temp-file replace prevents partial writes; checksum detects tampering or corruption.\n"
        "- **Rolling Snapshots (`backups/` & `backups/snapshots/`)**: Allows instant fallback or point-in-time restoration.\n"
    ),
    "test_batch6.py": (
        "from pathlib import Path\n"
        "import tempfile\n"
        "import unittest\n\n\n"
        "from ring_core.artifact_index import summarize_artifacts\n"
        "from ring_core.command_log import append_cli_audit\n"
        "from ring_core.memory_diff import diff_memory_lists\n"
        "from ring_core.memory_pin_policy import select_effective_pins\n"
        "from ring_core.room_registry import discover_rooms\n\n\n"
        "class TestSmackdownBatch6(unittest.TestCase):\n"
        "    def test_pins_diff_rooms_artifacts_and_cli_audit(self) -> None:\n"
        "        m1 = [{\"memory_id\": \"m1\", \"room_id\": \"main-ring\", \"pinned\": True}]\n"
        "        m2 = [\n"
        "            {\"memory_id\": \"m1\", \"room_id\": \"main-ring\", \"pinned\": True},\n"
        "            {\"memory_id\": \"m2\", \"room_id\": \"main-ring\", \"pinned\": True},\n"
        "        ]\n"
        "        pins = select_effective_pins(m2, room_id=\"main-ring\", limit=1)\n"
        "        self.assertEqual(len(pins), 1)\n"
        "        self.assertEqual(pins[0][\"memory_id\"], \"m2\")\n\n"
        "        diff = diff_memory_lists(m1, m2)\n"
        "        self.assertEqual(diff[\"added_count\"], 1)\n\n"
        "        rooms = discover_rooms([], m2, [])\n"
        "        self.assertTrue(any(r[\"room_id\"] == \"main-ring\" for r in rooms))\n\n"
        "        art_sum = summarize_artifacts({\"a1\": {\"size_bytes\": 120, \"uploaded_by\": \"SYS-A\"}})\n"
        "        self.assertEqual(art_sum[\"total_bytes\"], 120)\n\n"
        "        with tempfile.TemporaryDirectory() as tmp:\n"
        "            alog = Path(tmp) / \"cli_audit.jsonl\"\n"
        "            append_cli_audit(alog, \"status\", \"http://127.0.0.1:8000\", \"ok\")\n"
        "            self.assertTrue(alog.exists())\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    unittest.main()\n"
    ),
}


def main() -> None:
    created = []
    for rel, content in FILES.items():
        target = ROOT / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        created.append(rel)

    for rel in created:
        if rel.endswith(".py"):
            py_compile.compile(str(ROOT / rel), doraise=True)

    print(f"WROTE & COMPILED {len(created)} FILES (BATCH 6):")
    for item in created:
        print(f"  - {item}")

    proc = subprocess.run([sys.executable, "-m", "unittest", "discover", "-v"], cwd=ROOT)
    if proc.returncode != 0:
        sys.exit(proc.returncode)


if __name__ == "__main__":
    main()
