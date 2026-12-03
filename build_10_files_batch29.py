from pathlib import Path
import py_compile
import subprocess
import sys

ROOT = Path(__file__).resolve().parent

FILES = {
    "ring_core/memory_recent_by_room.py": (
        "def recent_memories_in_room(memories: list[dict], room_id: str, limit: int = 10) -> list[dict]:\n"
        "    safe_limit = max(1, int(limit))\n"
        "    rid = (room_id or \"\").strip()\n"
        "    if not rid:\n"
        "        return []\n"
        "    matched = [\n"
        "        dict(m) for m in memories\n"
        "        if m.get(\"room_id\") == rid and not m.get(\"superseded_by_id\")\n"
        "    ]\n"
        "    return matched[-safe_limit:]\n"
    ),
    "ring_core/relay_participant_count.py": (
        "def participant_mode_counts(participants: dict[str, dict]) -> dict[str, int]:\n"
        "    counts: dict[str, int] = {}\n"
        "    for _, rec in participants.items():\n"
        "        if not isinstance(rec, dict):\n"
        "            continue\n"
        "        mode = str(rec.get(\"mode\") or \"unspecified\").strip() or \"unspecified\"\n"
        "        counts[mode] = counts.get(mode, 0) + 1\n"
        "    return dict(sorted(counts.items()))\n"
    ),
    "ring_core/journal_tail_events.py": (
        "def tail_journal_events(events: list[dict], count: int = 20) -> list[dict]:\n"
        "    safe_count = max(1, int(count))\n"
        "    clean = [dict(e) for e in events if isinstance(e, dict)]\n"
        "    return clean[-safe_count:]\n"
    ),
    "ring_core/artifact_name_list.py": (
        "def list_artifact_filenames(artifacts: dict[str, dict]) -> list[str]:\n"
        "    names: list[str] = []\n"
        "    for _, rec in artifacts.items():\n"
        "        if not isinstance(rec, dict):\n"
        "            continue\n"
        "        fname = str(rec.get(\"filename\") or \"\").strip()\n"
        "        if fname:\n"
        "            names.append(fname)\n"
        "    return sorted(names)\n"
    ),
    "ring_core/text_line_count.py": (
        "def count_non_empty_lines(text: str | None) -> int:\n"
        "    if not text:\n"
        "        return 0\n"
        "    return sum(1 for ln in str(text).splitlines() if ln.strip())\n"
    ),
    "ops/room_memories.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.memory_recent_by_room import recent_memories_in_room\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"Show recent active memories for a room\")\n"
        "    parser.add_argument(\"--room\", default=\"main-ring\")\n"
        "    parser.add_argument(\"--limit\", type=int, default=10)\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    memories = []\n"
        "    if state_file.exists():\n"
        "        data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "        memories = data.get(\"memories\") or []\n"
        "    print(json.dumps(recent_memories_in_room(memories, args.room, limit=args.limit), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/journal_tail.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.journal_tail_events import tail_journal_events\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"Show the last N journal events\")\n"
        "    parser.add_argument(\"--count\", type=int, default=20)\n"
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
        "    print(json.dumps(tail_journal_events(events, count=args.count), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/artifact_names.py": (
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.artifact_name_list import list_artifact_filenames\n\n\n"
        "def main() -> None:\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    artifacts = {}\n"
        "    if state_file.exists():\n"
        "        data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "        artifacts = data.get(\"artifacts\") or {}\n"
        "    print(json.dumps(list_artifact_filenames(artifacts), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "docs/RELEASE_CHECKLIST.md": (
        "# Smackdown Ring Release Checklist\n\n"
        "- Compile all Python modules cleanly with `py_compile`.\n"
        "- Run the full test suite via `python -m unittest discover -v` with zero failures.\n"
        "- Verify `ring_state.json`, `ring_journal.jsonl`, and `backups/` integrity before live relay sessions.\n"
    ),
    "test_batch29.py": (
        "import unittest\n\n\n"
        "from ring_core.artifact_name_list import list_artifact_filenames\n"
        "from ring_core.journal_tail_events import tail_journal_events\n"
        "from ring_core.memory_recent_by_room import recent_memories_in_room\n"
        "from ring_core.relay_participant_count import participant_mode_counts\n"
        "from ring_core.text_line_count import count_non_empty_lines\n\n\n"
        "class TestSmackdownBatch29(unittest.TestCase):\n"
        "    def test_room_mems_mode_counts_tail_events_artifact_names_and_lines(self) -> None:\n"
        "        mems = [{\"memory_id\": \"m1\", \"room_id\": \"main-ring\", \"summary\": \"Keep local\"}]\n"
        "        self.assertEqual(len(recent_memories_in_room(mems, \"main-ring\")), 1)\n\n"
        "        mc = participant_mode_counts({\"A\": {\"mode\": \"local\"}, \"B\": {\"mode\": \"local\"}})\n"
        "        self.assertEqual(mc[\"local\"], 2)\n\n"
        "        tail = tail_journal_events([{\"event_type\": \"1\"}, {\"event_type\": \"2\"}], count=1)\n"
        "        self.assertEqual(len(tail), 1)\n"
        "        self.assertEqual(tail[0][\"event_type\"], \"2\")\n\n"
        "        names = list_artifact_filenames({\"a1\": {\"filename\": \"b.txt\"}, \"a2\": {\"filename\": \"a.txt\"}})\n"
        "        self.assertEqual(names, [\"a.txt\", \"b.txt\"])\n\n"
        "        self.assertEqual(count_non_empty_lines(\"line1\\n\\nline2\\n\"), 2)\n\n\n"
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

    print(f"WROTE & COMPILED {len(created)} FILES (BATCH 29):")
    for item in created:
        print(f"  - {item}")

    proc = subprocess.run([sys.executable, "-m", "unittest", "discover", "-v"], cwd=ROOT)
    if proc.returncode != 0:
        sys.exit(proc.returncode)


if __name__ == "__main__":
    main()
