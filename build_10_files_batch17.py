from pathlib import Path
import py_compile
import subprocess
import sys

ROOT = Path(__file__).resolve().parent

FILES = {
    "ring_core/memory_recent_by_author.py": (
        "def memories_by_author(memories: list[dict], author_id: str, limit: int = 25) -> list[dict]:\n"
        "    safe_limit = max(1, int(limit))\n"
        "    target = (author_id or \"\").strip()\n"
        "    if not target:\n"
        "        return []\n"
        "    matched = [\n"
        "        dict(m) for m in memories\n"
        "        if m.get(\"author_id\") == target and not m.get(\"superseded_by_id\")\n"
        "    ]\n"
        "    return matched[-safe_limit:]\n"
    ),
    "ring_core/relay_summary.py": (
        "def summarize_relay_bundle(bundle: dict) -> dict:\n"
        "    packets = bundle.get(\"packets\") or []\n"
        "    targets = [p.get(\"target_participant_id\") for p in packets if p.get(\"target_participant_id\")]\n"
        "    return {\n"
        "        \"ring_message_id\": bundle.get(\"ring_message_id\"),\n"
        "        \"room_id\": bundle.get(\"room_id\"),\n"
        "        \"packet_count\": len(packets),\n"
        "        \"targets\": targets,\n"
        "    }\n"
    ),
    "ring_core/state_keys_check.py": (
        "def inspect_state_structure(state: dict) -> dict:\n"
        "    expected = [\"participants\", \"projects\", \"artifacts\", \"messages\", \"memories\"]\n"
        "    present = {k: (k in state) for k in expected}\n"
        "    extra_keys = sorted(k for k in state.keys() if k not in expected)\n"
        "    return {\n"
        "        \"present\": present,\n"
        "        \"all_expected_present\": all(present.values()),\n"
        "        \"extra_keys\": extra_keys,\n"
        "    }\n"
    ),
    "ring_core/room_stats_multi.py": (
        "def multi_room_stats(rooms: list[str], memories: list[dict], messages: list[dict]) -> dict[str, dict]:\n"
        "    out: dict[str, dict] = {}\n"
        "    for r in rooms:\n"
        "        rid = str(r).strip()\n"
        "        if not rid:\n"
        "            continue\n"
        "        rmem = [m for m in memories if m.get(\"room_id\") == rid and not m.get(\"superseded_by_id\")]\n"
        "        rmsg = [x for x in messages if x.get(\"room_id\") == rid]\n"
        "        out[rid] = {\n"
        "            \"active_memories\": len(rmem),\n"
        "            \"pinned_memories\": sum(1 for x in rmem if x.get(\"pinned\")),\n"
        "            \"messages\": len(rmsg),\n"
        "        }\n"
        "    return out\n"
    ),
    "ring_core/cli_formatter.py": (
        "import json\n\n\n"
        "def format_cli_output(payload: object, as_json: bool = True) -> str:\n"
        "    if as_json:\n"
        "        return json.dumps(payload, indent=2, ensure_ascii=False)\n"
        "    if isinstance(payload, list):\n"
        "        return \"\\n\".join(str(x) for x in payload)\n"
        "    if isinstance(payload, dict):\n"
        "        return \"\\n\".join(f\"{k}: {v}\" for k, v in payload.items())\n"
        "    return str(payload)\n"
    ),
    "ops/author_memories.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.memory_recent_by_author import memories_by_author\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"List active memories by author\")\n"
        "    parser.add_argument(\"--author\", required=True)\n"
        "    parser.add_argument(\"--limit\", type=int, default=25)\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    memories = []\n"
        "    if state_file.exists():\n"
        "        data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "        memories = data.get(\"memories\") or []\n"
        "    print(json.dumps(memories_by_author(memories, args.author, limit=args.limit), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/multi_room_report.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.room_stats_multi import multi_room_stats\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"Compare metrics across rooms\")\n"
        "    parser.add_argument(\"--rooms\", nargs=\"+\", default=[\"main-ring\"])\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    data = json.loads(state_file.read_text(encoding=\"utf-8\")) if state_file.exists() else {}\n"
        "    stats = multi_room_stats(args.rooms, data.get(\"memories\") or [], data.get(\"messages\") or [])\n"
        "    print(json.dumps(stats, indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/state_inspect.py": (
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.state_keys_check import inspect_state_structure\n\n\n"
        "def main() -> None:\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    data = json.loads(state_file.read_text(encoding=\"utf-8\")) if state_file.exists() else {}\n"
        "    print(json.dumps(inspect_state_structure(data), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "docs/BACKUP_AND_RECOVERY.md": (
        "# Smackdown Ring Backup & Recovery\n\n"
        "- Inspect rolling snapshots via `python ops/backup_list.py`.\n"
        "- Verify the newest backup via `python ops/verify_latest_backup.py`.\n"
        "- Prune excess old snapshots while retaining the newest N via `python ops/prune_backups.py --keep 10`.\n"
    ),
    "test_batch17.py": (
        "import unittest\n\n\n"
        "from ring_core.cli_formatter import format_cli_output\n"
        "from ring_core.memory_recent_by_author import memories_by_author\n"
        "from ring_core.relay_summary import summarize_relay_bundle\n"
        "from ring_core.room_stats_multi import multi_room_stats\n"
        "from ring_core.state_keys_check import inspect_state_structure\n\n\n"
        "class TestSmackdownBatch17(unittest.TestCase):\n"
        "    def test_author_mems_relay_summary_state_keys_multi_room_and_cli_fmt(self) -> None:\n"
        "        mems = [{\"memory_id\": \"m1\", \"author_id\": \"SYS-A\", \"room_id\": \"main-ring\", \"pinned\": True}]\n"
        "        self.assertEqual(len(memories_by_author(mems, \"SYS-A\")), 1)\n\n"
        "        rel = summarize_relay_bundle({\"ring_message_id\": \"msg1\", \"room_id\": \"main-ring\", \"packets\": [{\"target_participant_id\": \"SYS-B\"}]})\n"
        "        self.assertEqual(rel[\"packet_count\"], 1)\n\n"
        "        info = inspect_state_structure({\"participants\": {}, \"projects\": {}, \"artifacts\": {}, \"messages\": [], \"memories\": []})\n"
        "        self.assertTrue(info[\"all_expected_present\"])\n\n"
        "        multi = multi_room_stats([\"main-ring\"], mems, [])\n"
        "        self.assertEqual(multi[\"main-ring\"][\"pinned_memories\"], 1)\n\n"
        "        txt = format_cli_output({\"ok\": True}, as_json=False)\n"
        "        self.assertIn(\"ok: True\", txt)\n\n\n"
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

    print(f"WROTE & COMPILED {len(created)} FILES (BATCH 17):")
    for item in created:
        print(f"  - {item}")

    proc = subprocess.run([sys.executable, "-m", "unittest", "discover", "-v"], cwd=ROOT)
    if proc.returncode != 0:
        sys.exit(proc.returncode)


if __name__ == "__main__":
    main()
