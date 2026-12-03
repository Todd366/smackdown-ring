from pathlib import Path
import py_compile
import subprocess
import sys

ROOT = Path(__file__).resolve().parent

FILES = {
    "ring_core/memory_recent_by_author.py": (
        "def recent_memories_by_author(\n"
        "    memories: list[dict],\n"
        "    author_id: str,\n"
        "    room_id: str | None = None,\n"
        "    limit: int = 10,\n"
        ") -> list[dict]:\n"
        "    safe_limit = max(1, int(limit))\n"
        "    wanted_author = (author_id or \"\").strip()\n"
        "    if not wanted_author:\n"
        "        return []\n"
        "    matched = [\n"
        "        dict(m) for m in memories\n"
        "        if not m.get(\"superseded_by_id\")\n"
        "        and str(m.get(\"author_id\") or \"\").strip() == wanted_author\n"
        "        and (room_id is None or m.get(\"room_id\") == room_id)\n"
        "    ]\n"
        "    return matched[-safe_limit:]\n"
    ),
    "ring_core/relay_target_validator.py": (
        "def filter_valid_targets(targets: list[str], known_ids: set[str] | None = None) -> tuple[list[str], list[str]]:\n"
        "    valid: list[str] = []\n"
        "    invalid: list[str] = []\n"
        "    for raw in targets:\n"
        "        if not isinstance(raw, str) or not raw.strip():\n"
        "            invalid.append(str(raw))\n"
        "            continue\n"
        "        pid = raw.strip()\n"
        "        if known_ids is not None and pid not in known_ids:\n"
        "            invalid.append(pid)\n"
        "            continue\n"
        "        if pid not in valid:\n"
        "            valid.append(pid)\n"
        "    return valid, invalid\n"
    ),
    "ring_core/journal_seq_range.py": (
        "def event_seq_bounds(events: list[dict]) -> dict:\n"
        "    seqs: list[int] = []\n"
        "    for evt in events:\n"
        "        if isinstance(evt, dict) and isinstance(evt.get(\"seq\"), int):\n"
        "            seqs.append(evt[\"seq\"])\n"
        "    if not seqs:\n"
        "        return {\"has_seq\": False, \"min_seq\": None, \"max_seq\": None, \"count\": 0}\n"
        "    return {\n"
        "        \"has_seq\": True,\n"
        "        \"min_seq\": min(seqs),\n"
        "        \"max_seq\": max(seqs),\n"
        "        \"count\": len(seqs),\n"
        "    }\n"
    ),
    "ring_core/room_project_count.py": (
        "def count_room_projects(projects: dict[str, dict], room_id: str) -> int:\n"
        "    rid = (room_id or \"\").strip()\n"
        "    if not rid:\n"
        "        return 0\n"
        "    return sum(\n"
        "        1 for rec in projects.values()\n"
        "        if isinstance(rec, dict) and rec.get(\"room_id\", \"main-ring\") == rid\n"
        "    )\n"
    ),
    "ring_core/suffix_stripper.py": (
        "def strip_suffix_casefold(text: str, suffix: str) -> str:\n"
        "    if not text or not suffix:\n"
        "        return text or \"\"\n"
        "    if text.lower().endswith(suffix.lower()):\n"
        "        return text[: len(text) - len(suffix)]\n"
        "    return text\n"
    ),
    "ops/author_memories.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.memory_recent_by_author import recent_memories_by_author\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"Show recent active memories by author\")\n"
        "    parser.add_argument(\"--author\", required=True)\n"
        "    parser.add_argument(\"--room\", default=None)\n"
        "    parser.add_argument(\"--limit\", type=int, default=10)\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    memories = []\n"
        "    if state_file.exists():\n"
        "        data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "        memories = data.get(\"memories\") or []\n"
        "    print(json.dumps(recent_memories_by_author(memories, args.author, room_id=args.room, limit=args.limit), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/journal_seq_bounds.py": (
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.journal_seq_range import event_seq_bounds\n\n\n"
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
        "    print(json.dumps(event_seq_bounds(events), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/room_project_count.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.room_project_count import count_room_projects\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"Count projects associated with a room\")\n"
        "    parser.add_argument(\"--room\", default=\"main-ring\")\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    projects = {}\n"
        "    if state_file.exists():\n"
        "        data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "        projects = data.get(\"projects\") or {}\n"
        "    print(json.dumps({\"room_id\": args.room, \"projects\": count_room_projects(projects, args.room)}, indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "docs/BATCH_32_SUMMARY.md": (
        "# Smackdown Ring Batch 32 Summary\n\n"
        "- Adds author-scoped recent memory filtering, relay target validation against known IDs, journal sequence bounds inspection, room project counting, and case-insensitive suffix stripping.\n"
        "- Includes CLI tools under `ops/` and unit test coverage in `test_batch32.py`.\n"
    ),
    "test_batch32.py": (
        "import unittest\n\n\n"
        "from ring_core.journal_seq_range import event_seq_bounds\n"
        "from ring_core.memory_recent_by_author import recent_memories_by_author\n"
        "from ring_core.relay_target_validator import filter_valid_targets\n"
        "from ring_core.room_project_count import count_room_projects\n"
        "from ring_core.suffix_stripper import strip_suffix_casefold\n\n\n"
        "class TestSmackdownBatch32(unittest.TestCase):\n"
        "    def test_author_mems_target_validator_seq_bounds_room_projs_and_suffix(self) -> None:\n"
        "        mems = [{\"memory_id\": \"m1\", \"author_id\": \"SYS-A\", \"room_id\": \"main-ring\"}]\n"
        "        got = recent_memories_by_author(mems, \"SYS-A\", room_id=\"main-ring\", limit=5)\n"
        "        self.assertEqual(len(got), 1)\n\n"
        "        valid, invalid = filter_valid_targets([\"SYS-A\", \"UNKNOWN\"], {\"SYS-A\"})\n"
        "        self.assertEqual(valid, [\"SYS-A\"])\n"
        "        self.assertEqual(invalid, [\"UNKNOWN\"])\n\n"
        "        bounds = event_seq_bounds([{\"seq\": 1}, {\"seq\": 4}])\n"
        "        self.assertEqual(bounds[\"min_seq\"], 1)\n"
        "        self.assertEqual(bounds[\"max_seq\"], 4)\n\n"
        "        projs = {\"p1\": {\"room_id\": \"main-ring\"}, \"p2\": {\"room_id\": \"other\"}}\n"
        "        self.assertEqual(count_room_projects(projs, \"main-ring\"), 1)\n\n"
        "        self.assertEqual(strip_suffix_casefold(\"notes.MD\", \".md\"), \"notes\")\n\n\n"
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

    print(f"WROTE & COMPILED {len(created)} FILES (BATCH 32):")
    for item in created:
        print(f"  - {item}")

    proc = subprocess.run([sys.executable, "-m", "unittest", "discover", "-v"], cwd=ROOT)
    if proc.returncode != 0:
        sys.exit(proc.returncode)


if __name__ == "__main__":
    main()
