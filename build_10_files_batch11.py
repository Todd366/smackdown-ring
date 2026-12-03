from pathlib import Path
import py_compile
import subprocess
import sys

ROOT = Path(__file__).resolve().parent

FILES = {
    "ring_core/memory_digest_by_kind.py": (
        "def group_memories_by_kind(memories: list[dict], room_id: str | None = None) -> dict[str, list[dict]]:\n"
        "    grouped: dict[str, list[dict]] = {}\n"
        "    for m in memories:\n"
        "        if m.get(\"superseded_by_id\"):\n"
        "            continue\n"
        "        if room_id and m.get(\"room_id\") != room_id:\n"
        "            continue\n"
        "        kind = str(m.get(\"kind\") or \"fact\")\n"
        "        grouped.setdefault(kind, []).append(dict(m))\n"
        "    return grouped\n"
    ),
    "ring_core/handoff_diff.py": (
        "def compare_pin_sets(prev_pins: list[str], next_pins: list[str]) -> dict:\n"
        "    prev_set = {str(x).strip() for x in prev_pins if str(x).strip()}\n"
        "    next_set = {str(x).strip() for x in next_pins if str(x).strip()}\n"
        "    added = sorted(next_set - prev_set)\n"
        "    dropped = sorted(prev_set - next_set)\n"
        "    retained = sorted(prev_set & next_set)\n"
        "    return {\n"
        "        \"added\": added,\n"
        "        \"dropped\": dropped,\n"
        "        \"retained\": retained,\n"
        "        \"changed\": bool(added or dropped),\n"
        "    }\n"
    ),
    "ring_core/participant_filter.py": (
        "def filter_participants(participants: dict[str, dict], status: str | None = None, connection_mode: str | None = None) -> list[dict]:\n"
        "    out: list[dict] = []\n"
        "    for pid, rec in sorted(participants.items()):\n"
        "        if status and rec.get(\"status\") != status:\n"
        "            continue\n"
        "        if connection_mode and rec.get(\"connection_mode\") != connection_mode:\n"
        "            continue\n"
        "        row = dict(rec)\n"
        "        row.setdefault(\"participant_id\", pid)\n"
        "        out.append(row)\n"
        "    return out\n"
    ),
    "ring_core/json_repair.py": (
        "import json\n"
        "from typing import Any\n\n\n"
        "def safe_parse_json_object(raw: str) -> tuple[bool, dict[str, Any] | None]:\n"
        "    if not isinstance(raw, str) or not raw.strip():\n"
        "        return False, None\n"
        "    try:\n"
        "        parsed = json.loads(raw)\n"
        "    except json.JSONDecodeError:\n"
        "        return False, None\n"
        "    if not isinstance(parsed, dict):\n"
        "        return False, None\n"
        "    return True, parsed\n"
    ),
    "ring_core/release_info.py": (
        "RING_VERSION = \"1.1.0\"\n"
        "RING_CODENAME = \"ON-THE-FACE-OF-THE-EARTH\"\n\n\n"
        "def release_metadata() -> dict:\n"
        "    return {\n"
        "        \"name\": \"Smackdown Ring\",\n"
        "        \"version\": RING_VERSION,\n"
        "        \"codename\": RING_CODENAME,\n"
        "        \"api_key_required\": False,\n"
        "    }\n"
    ),
    "ops/kind_report.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.memory_digest_by_kind import group_memories_by_kind\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"Group active memories by kind\")\n"
        "    parser.add_argument(\"--room\", default=None)\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    memories = []\n"
        "    if state_file.exists():\n"
        "        data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "        memories = data.get(\"memories\") or []\n"
        "    grouped = group_memories_by_kind(memories, room_id=args.room)\n"
        "    summary = {k: len(v) for k, v in grouped.items()}\n"
        "    print(json.dumps({\"counts_by_kind\": summary, \"grouped\": grouped}, indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/participant_list.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.participant_filter import filter_participants\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"List registered Smackdown Ring participants\")\n"
        "    parser.add_argument(\"--status\", default=None)\n"
        "    parser.add_argument(\"--mode\", default=None)\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    participants = {}\n"
        "    if state_file.exists():\n"
        "        data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "        participants = data.get(\"participants\") or {}\n"
        "    print(json.dumps(filter_participants(participants, status=args.status, connection_mode=args.mode), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/version_info.py": (
        "import json\n\n\n"
        "from ring_core.release_info import release_metadata\n\n\n"
        "def main() -> None:\n"
        "    print(json.dumps(release_metadata(), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "docs/RESILIENCE_NOTES.md": (
        "# Smackdown Ring Resilience Notes\n\n"
        "- Designed to run locally on lightweight hardware or Termux without cloud key dependencies.\n"
        "- Combines append-only event journaling (`ring_journal.jsonl`), atomic state writes, SHA-256 checksums, and rolling snapshots.\n"
        "- Supports memory supersession, compaction checkpoints, session handoff packs, and full journal replay.\n"
    ),
    "test_batch11.py": (
        "import unittest\n\n\n"
        "from ring_core.handoff_diff import compare_pin_sets\n"
        "from ring_core.json_repair import safe_parse_json_object\n"
        "from ring_core.memory_digest_by_kind import group_memories_by_kind\n"
        "from ring_core.participant_filter import filter_participants\n"
        "from ring_core.release_info import release_metadata\n\n\n"
        "class TestSmackdownBatch11(unittest.TestCase):\n"
        "    def test_kind_groups_pin_diff_participants_json_parse_and_release(self) -> None:\n"
        "        mems = [\n"
        "            {\"memory_id\": \"m1\", \"kind\": \"rule\", \"room_id\": \"main-ring\", \"summary\": \"R1\"},\n"
        "            {\"memory_id\": \"m2\", \"kind\": \"fact\", \"room_id\": \"main-ring\", \"summary\": \"F1\"},\n"
        "        ]\n"
        "        grouped = group_memories_by_kind(mems, room_id=\"main-ring\")\n"
        "        self.assertEqual(len(grouped[\"rule\"]), 1)\n\n"
        "        diff = compare_pin_sets([\"R1\", \"R2\"], [\"R2\", \"R3\"])\n"
        "        self.assertEqual(diff[\"added\"], [\"R3\"])\n"
        "        self.assertEqual(diff[\"dropped\"], [\"R1\"])\n\n"
        "        parts = {\"P1\": {\"status\": \"active\", \"connection_mode\": \"manual_relay\"}}\n"
        "        self.assertEqual(len(filter_participants(parts, status=\"active\")), 1)\n\n"
        "        ok, obj = safe_parse_json_object('{\"k\": 1}')\n"
        "        self.assertTrue(ok)\n"
        "        self.assertEqual(obj, {\"k\": 1})\n\n"
        "        meta = release_metadata()\n"
        "        self.assertFalse(meta[\"api_key_required\"])\n\n\n"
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

    print(f"WROTE & COMPILED {len(created)} FILES (BATCH 11):")
    for item in created:
        print(f"  - {item}")

    proc = subprocess.run([sys.executable, "-m", "unittest", "discover", "-v"], cwd=ROOT)
    if proc.returncode != 0:
        sys.exit(proc.returncode)


if __name__ == "__main__":
    main()
