from pathlib import Path
import py_compile
import subprocess
import sys

ROOT = Path(__file__).resolve().parent

FILES = {
    "ring_core/memory_resolver.py": (
        "def resolve_memory_conflicts(memories: list[dict]) -> dict:\n"
        "    active = [dict(m) for m in memories if not m.get(\"superseded_by_id\")]\n"
        "    by_key: dict[tuple[str, str], list[dict]] = {}\n"
        "    for m in active:\n"
        "        key = (str(m.get(\"room_id\", \"main-ring\")), str(m.get(\"kind\", \"fact\")))\n"
        "        by_key.setdefault(key, []).append(m)\n"
        "    groups = []\n"
        "    for (room_id, kind), items in sorted(by_key.items()):\n"
        "        pinned_items = [x for x in items if x.get(\"pinned\")]\n"
        "        if len(pinned_items) > 1:\n"
        "            groups.append({\n"
        "                \"room_id\": room_id,\n"
        "                \"kind\": kind,\n"
        "                \"multiple_pinned_count\": len(pinned_items),\n"
        "                \"memory_ids\": [x.get(\"memory_id\") for x in pinned_items],\n"
        "            })\n"
        "    return {\n"
        "        \"active_count\": len(active),\n"
        "        \"multi_pinned_groups\": groups,\n"
        "        \"has_multi_pinned_warnings\": len(groups) > 0,\n"
        "    }\n"
    ),
    "ring_core/context_budget.py": (
        "def fit_memories_to_char_budget(memories: list[dict], max_chars: int = 4000) -> list[dict]:\n"
        "    safe_budget = max(120, int(max_chars))\n"
        "    ordered = sorted(\n"
        "        [dict(m) for m in memories if not m.get(\"superseded_by_id\")],\n"
        "        key=lambda m: (0 if m.get(\"pinned\") else 1),\n"
        "    )\n"
        "    selected: list[dict] = []\n"
        "    used = 0\n"
        "    for item in ordered:\n"
        "        line = f\"[{item.get('kind', 'fact')}] {item.get('summary', '')}\"\n"
        "        cost = len(line) + 1\n"
        "        if selected and (used + cost) > safe_budget:\n"
        "            continue\n"
        "        if not selected and cost > safe_budget:\n"
        "            truncated = dict(item)\n"
        "            truncated[\"summary\"] = str(item.get(\"summary\", \"\"))[: safe_budget - 20]\n"
        "            selected.append(truncated)\n"
        "            break\n"
        "        selected.append(item)\n"
        "        used += cost\n"
        "    return selected\n"
    ),
    "ring_core/snapshot_verify.py": (
        "import hashlib\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "def verify_snapshot_file(snap_path: Path) -> dict:\n"
        "    target = snap_path.resolve()\n"
        "    if not target.is_file():\n"
        "        return {\"file\": str(target), \"exists\": False, \"valid_json\": False, \"sha256\": None}\n"
        "    raw = target.read_bytes()\n"
        "    digest = hashlib.sha256(raw).hexdigest()\n"
        "    valid_json = False\n"
        "    keys: list[str] = []\n"
        "    try:\n"
        "        parsed = json.loads(raw.decode(\"utf-8\"))\n"
        "        if isinstance(parsed, dict):\n"
        "            valid_json = True\n"
        "            keys = sorted(str(k) for k in parsed.keys())\n"
        "    except (UnicodeDecodeError, json.JSONDecodeError):\n"
        "        valid_json = False\n"
        "    return {\n"
        "        \"file\": str(target),\n"
        "        \"exists\": True,\n"
        "        \"size_bytes\": len(raw),\n"
        "        \"sha256\": digest,\n"
        "        \"valid_json\": valid_json,\n"
        "        \"top_level_keys\": keys,\n"
        "    }\n"
    ),
    "ring_core/participant_matrix.py": (
        "def build_relay_matrix(participant_ids: list[str]) -> list[dict]:\n"
        "    clean = []\n"
        "    for pid in participant_ids:\n"
        "        if isinstance(pid, str) and pid.strip() and pid.strip() not in clean:\n"
        "            clean.append(pid.strip())\n"
        "    edges: list[dict] = []\n"
        "    for src in clean:\n"
        "        for dst in clean:\n"
        "            if src != dst:\n"
        "                edges.append({\"from\": src, \"to\": dst})\n"
        "    return edges\n"
    ),
    "ring_core/health_summary.py": (
        "from ring_core.models import utc_now_iso\n\n\n"
        "def build_system_health_card(\n"
        "    participants_count: int,\n"
        "    projects_count: int,\n"
        "    artifacts_count: int,\n"
        "    messages_count: int,\n"
        "    memories_count: int,\n"
        "    journal_healthy: bool,\n"
        "    checksum_ok: bool | None,\n"
        ") -> dict:\n"
        "    overall_ok = bool(journal_healthy) and (checksum_ok is not False)\n"
        "    return {\n"
        "        \"status\": \"healthy\" if overall_ok else \"degraded\",\n"
        "        \"timestamp\": utc_now_iso(),\n"
        "        \"counts\": {\n"
        "            \"participants\": participants_count,\n"
        "            \"projects\": projects_count,\n"
        "            \"artifacts\": artifacts_count,\n"
        "            \"messages\": messages_count,\n"
        "            \"memories\": memories_count,\n"
        "        },\n"
        "        \"persistence\": {\n"
        "            \"journal_healthy\": bool(journal_healthy),\n"
        "            \"checksum_ok\": checksum_ok,\n"
        "        },\n"
        "    }\n"
    ),
    "ops/conflict_scan.py": (
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.conflict_detector import detect_duplicate_summaries\n"
        "from ring_core.memory_resolver import resolve_memory_conflicts\n\n\n"
        "def main() -> None:\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    memories = []\n"
        "    if state_file.exists():\n"
        "        data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "        memories = data.get(\"memories\") or []\n"
        "    report = {\n"
        "        \"duplicate_summaries\": detect_duplicate_summaries(memories),\n"
        "        \"multi_pinned_scan\": resolve_memory_conflicts(memories),\n"
        "    }\n"
        "    print(json.dumps(report, indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/verify_latest_backup.py": (
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.snapshot_verify import verify_snapshot_file\n\n\n"
        "def main() -> None:\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    backups_dir = root / \"backups\"\n"
        "    snaps = sorted(backups_dir.glob(\"ring_state_*.json\")) if backups_dir.exists() else []\n"
        "    if not snaps:\n"
        "        print(json.dumps({\"found\": False, \"message\": \"No rolling backups found\"}, indent=2))\n"
        "        return\n"
        "    print(json.dumps(verify_snapshot_file(snaps[-1]), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/budget_preview.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.context_budget import fit_memories_to_char_budget\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"Preview memories fitting a character budget\")\n"
        "    parser.add_argument(\"--max-chars\", type=int, default=2000)\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    memories = []\n"
        "    if state_file.exists():\n"
        "        data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "        memories = data.get(\"memories\") or []\n"
        "    fitted = fit_memories_to_char_budget(memories, max_chars=args.max_chars)\n"
        "    print(json.dumps({\"selected_count\": len(fitted), \"memories\": fitted}, indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "docs/MEMORY_OPERATIONS.md": (
        "# Smackdown Ring Memory Operations Guide\n\n"
        "## Budgeted Context & Conflict Scans\n"
        "- Use `ops/budget_preview.py --max-chars 2000` to fit pinned + recent active memories into a fixed context window.\n"
        "- Use `ops/conflict_scan.py` to check for duplicate summaries or multiple pinned entries per room/kind.\n"
        "- Use `ops/verify_latest_backup.py` to confirm the newest backup snapshot is valid JSON and compute its SHA-256.\n"
    ),
    "test_batch8.py": (
        "from pathlib import Path\n"
        "import tempfile\n"
        "import unittest\n\n\n"
        "from ring_core.context_budget import fit_memories_to_char_budget\n"
        "from ring_core.health_summary import build_system_health_card\n"
        "from ring_core.memory_resolver import resolve_memory_conflicts\n"
        "from ring_core.participant_matrix import build_relay_matrix\n"
        "from ring_core.snapshot_verify import verify_snapshot_file\n\n\n"
        "class TestSmackdownBatch8(unittest.TestCase):\n"
        "    def test_resolver_budget_snapshot_matrix_and_health_card(self) -> None:\n"
        "        mems = [\n"
        "            {\"memory_id\": \"m1\", \"room_id\": \"main-ring\", \"kind\": \"rule\", \"summary\": \"Rule 1\", \"pinned\": True},\n"
        "            {\"memory_id\": \"m2\", \"room_id\": \"main-ring\", \"kind\": \"rule\", \"summary\": \"Rule 2\", \"pinned\": True},\n"
        "            {\"memory_id\": \"m3\", \"room_id\": \"main-ring\", \"kind\": \"fact\", \"summary\": \"Detail\", \"pinned\": False},\n"
        "        ]\n"
        "        res = resolve_memory_conflicts(mems)\n"
        "        self.assertTrue(res[\"has_multi_pinned_warnings\"])\n\n"
        "        fitted = fit_memories_to_char_budget(mems, max_chars=200)\n"
        "        self.assertGreaterEqual(len(fitted), 1)\n\n"
        "        edges = build_relay_matrix([\"SYS-A\", \"SYS-B\", \"SYS-A\"])\n"
        "        self.assertEqual(len(edges), 2)\n\n"
        "        card = build_system_health_card(2, 1, 1, 5, 3, True, True)\n"
        "        self.assertEqual(card[\"status\"], \"healthy\")\n\n"
        "        with tempfile.TemporaryDirectory() as tmp:\n"
        "            sf = Path(tmp) / \"snap.json\"\n"
        "            sf.write_text('{\"memories\":[]}', encoding=\"utf-8\")\n"
        "            info = verify_snapshot_file(sf)\n"
        "            self.assertTrue(info[\"valid_json\"])\n"
        "            self.assertEqual(len(info[\"sha256\"]), 64)\n\n\n"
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

    print(f"WROTE & COMPILED {len(created)} FILES (BATCH 8):")
    for item in created:
        print(f"  - {item}")

    proc = subprocess.run([sys.executable, "-m", "unittest", "discover", "-v"], cwd=ROOT)
    if proc.returncode != 0:
        sys.exit(proc.returncode)


if __name__ == "__main__":
    main()
