from pathlib import Path
import py_compile
import subprocess
import sys

ROOT = Path(__file__).resolve().parent

FILES = {
    "ring_core/memory_recent_facts.py": (
        "def recent_facts(memories: list[dict], room_id: str | None = None, limit: int = 10) -> list[dict]:\n"
        "    safe_limit = max(1, int(limit))\n"
        "    matched = [\n"
        "        dict(m) for m in memories\n"
        "        if m.get(\"kind\") == \"fact\"\n"
        "        and not m.get(\"superseded_by_id\")\n"
        "        and (room_id is None or m.get(\"room_id\") == room_id)\n"
        "    ]\n"
        "    return matched[-safe_limit:]\n"
    ),
    "ring_core/relay_target_names.py": (
        "def resolve_target_names(targets: list[str], participants: dict[str, dict]) -> list[str]:\n"
        "    out: list[str] = []\n"
        "    for raw in targets:\n"
        "        if not isinstance(raw, str):\n"
        "            continue\n"
        "        pid = raw.strip()\n"
        "        if not pid:\n"
        "            continue\n"
        "        rec = participants.get(pid)\n"
        "        label = rec.get(\"name\") if isinstance(rec, dict) and rec.get(\"name\") else pid\n"
        "        out.append(str(label))\n"
        "    return out\n"
    ),
    "ring_core/journal_last_event.py": (
        "def get_last_journal_event(events: list[dict]) -> dict | None:\n"
        "    for evt in reversed(events):\n"
        "        if isinstance(evt, dict):\n"
        "            return dict(evt)\n"
        "    return None\n"
    ),
    "ring_core/memory_tag_search.py": (
        "def memories_with_tag(memories: list[dict], tag: str, room_id: str | None = None) -> list[dict]:\n"
        "    needle = (tag or \"\").strip().lower()\n"
        "    if not needle:\n"
        "        return []\n"
        "    out: list[dict] = []\n"
        "    for m in memories:\n"
        "        if m.get(\"superseded_by_id\"):\n"
        "            continue\n"
        "        if room_id and m.get(\"room_id\") != room_id:\n"
        "            continue\n"
        "        tags = [str(t).strip().lower() for t in (m.get(\"tags\") or [])]\n"
        "        if needle in tags:\n"
        "            out.append(dict(m))\n"
        "    return out\n"
    ),
    "ring_core/iso_date_prefix.py": (
        "def extract_iso_date(ts: str | None) -> str | None:\n"
        "    if not isinstance(ts, str) or len(ts) < 10:\n"
        "        return None\n"
        "    candidate = ts[:10]\n"
        "    parts = candidate.split(\"-\")\n"
        "    if len(parts) == 3 and all(p.isdigit() for p in parts):\n"
        "        return candidate\n"
        "    return None\n"
    ),
    "ops/facts_recent.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.memory_recent_facts import recent_facts\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"Show recent active fact memories\")\n"
        "    parser.add_argument(\"--room\", default=None)\n"
        "    parser.add_argument(\"--limit\", type=int, default=10)\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    memories = []\n"
        "    if state_file.exists():\n"
        "        data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "        memories = data.get(\"memories\") or []\n"
        "    print(json.dumps(recent_facts(memories, room_id=args.room, limit=args.limit), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/last_journal_event.py": (
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.journal_last_event import get_last_journal_event\n\n\n"
        "def main() -> None:\n"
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
        "    print(json.dumps(get_last_journal_event(events), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/memories_by_tag.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.memory_tag_search import memories_with_tag\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"Find active memories matching a tag\")\n"
        "    parser.add_argument(\"--tag\", required=True)\n"
        "    parser.add_argument(\"--room\", default=None)\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    memories = []\n"
        "    if state_file.exists():\n"
        "        data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "        memories = data.get(\"memories\") or []\n"
        "    print(json.dumps(memories_with_tag(memories, args.tag, room_id=args.room), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "docs/TESTING_GUIDE.md": (
        "# Smackdown Ring Testing Guide\n\n"
        "- Run `python -m unittest discover -v` to execute all unit and integration tests.\n"
        "- Run `bash ops/verify_ring.sh` for full compilation and verification checks.\n"
        "- Every new helper module in `ring_core/` should have corresponding coverage in `test_batchN.py`.\n"
    ),
    "test_batch26.py": (
        "import unittest\n\n\n"
        "from ring_core.iso_date_prefix import extract_iso_date\n"
        "from ring_core.journal_last_event import get_last_journal_event\n"
        "from ring_core.memory_recent_facts import recent_facts\n"
        "from ring_core.memory_tag_search import memories_with_tag\n"
        "from ring_core.relay_target_names import resolve_target_names\n\n\n"
        "class TestSmackdownBatch26(unittest.TestCase):\n"
        "    def test_facts_target_names_last_event_tag_search_and_iso_date(self) -> None:\n"
        "        mems = [{\"memory_id\": \"m1\", \"kind\": \"fact\", \"room_id\": \"main-ring\", \"tags\": [\"Core\"]}]\n"
        "        facts = recent_facts(mems, room_id=\"main-ring\", limit=5)\n"
        "        self.assertEqual(len(facts), 1)\n\n"
        "        tagged = memories_with_tag(mems, \"core\")\n"
        "        self.assertEqual(len(tagged), 1)\n\n"
        "        names = resolve_target_names([\"SYS-A\", \"SYS-B\"], {\"SYS-A\": {\"name\": \"Alpha\"}})\n"
        "        self.assertEqual(names, [\"Alpha\", \"SYS-B\"])\n\n"
        "        last = get_last_journal_event([{\"event_type\": \"one\"}, {\"event_type\": \"two\"}])\n"
        "        self.assertEqual(last[\"event_type\"], \"two\")\n\n"
        "        self.assertEqual(extract_iso_date(\"2026-12-03T18:00:00Z\"), \"2026-12-03\")\n"
        "        self.assertIsNone(extract_iso_date(\"not-a-date\"))\n\n\n"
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

    print(f"WROTE & COMPILED {len(created)} FILES (BATCH 26):")
    for item in created:
        print(f"  - {item}")

    proc = subprocess.run([sys.executable, "-m", "unittest", "discover", "-v"], cwd=ROOT)
    if proc.returncode != 0:
        sys.exit(proc.returncode)


if __name__ == "__main__":
    main()
