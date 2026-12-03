from pathlib import Path
import py_compile
import subprocess
import sys

ROOT = Path(__file__).resolve().parent

FILES = {
    "ring_core/memory_recent_rules.py": (
        "def recent_rules(memories: list[dict], room_id: str | None = None, limit: int = 10) -> list[dict]:\n"
        "    safe_limit = max(1, int(limit))\n"
        "    matched = [\n"
        "        dict(m) for m in memories\n"
        "        if m.get(\"kind\") == \"rule\"\n"
        "        and not m.get(\"superseded_by_id\")\n"
        "        and (room_id is None or m.get(\"room_id\") == room_id)\n"
        "    ]\n"
        "    return matched[-safe_limit:]\n"
    ),
    "ring_core/relay_payload_check.py": (
        "def validate_relay_payload(payload: dict) -> tuple[bool, str]:\n"
        "    if not isinstance(payload, dict):\n"
        "        return False, \"payload must be a dict\"\n"
        "    content = payload.get(\"content\")\n"
        "    if not isinstance(content, str) or not content.strip():\n"
        "        return False, \"content must be a non-empty string\"\n"
        "    room_id = payload.get(\"room_id\")\n"
        "    if room_id is not None and (not isinstance(room_id, str) or not room_id.strip()):\n"
        "        return False, \"room_id must be a non-empty string when provided\"\n"
        "    return True, \"ok\"\n"
    ),
    "ring_core/journal_event_filter.py": (
        "def filter_journal_events(events: list[dict], event_type: str | None = None, limit: int = 50) -> list[dict]:\n"
        "    safe_limit = max(1, int(limit))\n"
        "    out: list[dict] = []\n"
        "    for evt in events:\n"
        "        if not isinstance(evt, dict):\n"
        "            continue\n"
        "        if event_type and evt.get(\"event_type\") != event_type:\n"
        "            continue\n"
        "        out.append(dict(evt))\n"
        "    return out[-safe_limit:]\n"
    ),
    "ring_core/artifact_lookup_by_id.py": (
        "def get_artifact_record(artifacts: dict[str, dict], artifact_id: str) -> dict | None:\n"
        "    aid = (artifact_id or \"\").strip()\n"
        "    if not aid or aid not in artifacts:\n"
        "        return None\n"
        "    rec = dict(artifacts[aid])\n"
        "    rec.setdefault(\"artifact_id\", aid)\n"
        "    return rec\n"
    ),
    "ring_core/dict_merge.py": (
        "def merge_flat_dicts(base: dict, override: dict) -> dict:\n"
        "    merged = dict(base)\n"
        "    for k, v in override.items():\n"
        "        if v is not None:\n"
        "            merged[k] = v\n"
        "    return merged\n"
    ),
    "ops/rules_list.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.memory_recent_rules import recent_rules\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"Show recent active rule memories\")\n"
        "    parser.add_argument(\"--room\", default=None)\n"
        "    parser.add_argument(\"--limit\", type=int, default=10)\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    memories = []\n"
        "    if state_file.exists():\n"
        "        data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "        memories = data.get(\"memories\") or []\n"
        "    print(json.dumps(recent_rules(memories, room_id=args.room, limit=args.limit), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/journal_filter.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.journal_event_filter import filter_journal_events\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"Filter journal events by event_type\")\n"
        "    parser.add_argument(\"--type\", default=None)\n"
        "    parser.add_argument(\"--limit\", type=int, default=50)\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    jpath = root / \"ring_journal.jsonl\"\n"
        "    events = []\n"
        "    if jpath.exists():\n"
        "        for line in jpath.read_text(encoding=\"utf-8\").splitlines():\n"
        "            if line.strip():\n"
        "                try:\n"
        "                    events.append(json.loads(line))\n"
        "                except json.JSONDecodeError:\n"
        "                    pass\n"
        "    print(json.dumps(filter_journal_events(events, event_type=args.type, limit=args.limit), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/artifact_show.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.artifact_lookup_by_id import get_artifact_record\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"Show metadata for one artifact\")\n"
        "    parser.add_argument(\"--id\", required=True)\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    artifacts = {}\n"
        "    if state_file.exists():\n"
        "        data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "        artifacts = data.get(\"artifacts\") or {}\n"
        "    print(json.dumps(get_artifact_record(artifacts, args.id), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "docs/OPERATIONS_RUNBOOK.md": (
        "# Smackdown Ring Operations Runbook\n\n"
        "- **Startup & Verification**: Run `bash ops/verify_ring.sh` before starting the server (`bash ops/start_ring.sh`).\n"
        "- **Inspect State & Memory**: Use `ops/state_counts.py`, `ops/rules_list.py`, `ops/decisions_list.py`, and `ops/recent_pins.py`.\n"
        "- **Recovery & Hygiene**: Monitor `ring_journal.jsonl` with `ops/journal_metrics.py` and verify snapshots with `ops/verify_latest_backup.py`.\n"
    ),
    "test_batch23.py": (
        "import unittest\n\n\n"
        "from ring_core.artifact_lookup_by_id import get_artifact_record\n"
        "from ring_core.dict_merge import merge_flat_dicts\n"
        "from ring_core.journal_event_filter import filter_journal_events\n"
        "from ring_core.memory_recent_rules import recent_rules\n"
        "from ring_core.relay_payload_check import validate_relay_payload\n\n\n"
        "class TestSmackdownBatch23(unittest.TestCase):\n"
        "    def test_rules_relay_check_journal_filter_artifact_lookup_and_merge(self) -> None:\n"
        "        mems = [{\"memory_id\": \"m1\", \"kind\": \"rule\", \"room_id\": \"main-ring\", \"summary\": \"Stay local\"}]\n"
        "        rules = recent_rules(mems, room_id=\"main-ring\", limit=5)\n"
        "        self.assertEqual(len(rules), 1)\n\n"
        "        ok, reason = validate_relay_payload({\"content\": \"Hello\"})\n"
        "        self.assertTrue(ok)\n"
        "        self.assertEqual(reason, \"ok\")\n\n"
        "        evts = filter_journal_events([{\"event_type\": \"a\"}, {\"event_type\": \"b\"}], event_type=\"a\")\n"
        "        self.assertEqual(len(evts), 1)\n\n"
        "        art = get_artifact_record({\"a1\": {\"filename\": \"x.txt\"}}, \"a1\")\n"
        "        self.assertEqual(art[\"filename\"], \"x.txt\")\n\n"
        "        merged = merge_flat_dicts({\"a\": 1, \"b\": 2}, {\"b\": 9, \"c\": None})\n"
        "        self.assertEqual(merged, {\"a\": 1, \"b\": 9, \"c\": None})\n\n\n"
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

    print(f"WROTE & COMPILED {len(created)} FILES (BATCH 23):")
    for item in created:
        print(f"  - {item}")

    proc = subprocess.run([sys.executable, "-m", "unittest", "discover", "-v"], cwd=ROOT)
    if proc.returncode != 0:
        sys.exit(proc.returncode)


if __name__ == "__main__":
    main()
