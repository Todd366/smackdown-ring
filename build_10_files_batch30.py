from pathlib import Path
import py_compile
import subprocess
import sys

ROOT = Path(__file__).resolve().parent

FILES = {
    "ring_core/memory_recent_by_kind_and_room.py": (
        "def recent_memories_filtered(\n"
        "    memories: list[dict],\n"
        "    kind: str | None = None,\n"
        "    room_id: str | None = None,\n"
        "    limit: int = 10,\n"
        ") -> list[dict]:\n"
        "    safe_limit = max(1, int(limit))\n"
        "    wanted_kind = (kind or \"\").strip().lower() or None\n"
        "    wanted_room = (room_id or \"\").strip() or None\n"
        "    matched = [\n"
        "        dict(m) for m in memories\n"
        "        if not m.get(\"superseded_by_id\")\n"
        "        and (wanted_kind is None or str(m.get(\"kind\") or \"\").strip().lower() == wanted_kind)\n"
        "        and (wanted_room is None or m.get(\"room_id\") == wanted_room)\n"
        "    ]\n"
        "    return matched[-safe_limit:]\n"
    ),
    "ring_core/relay_participant_ids.py": (
        "def list_participant_ids(participants: dict[str, dict]) -> list[str]:\n"
        "    ids = [str(k).strip() for k in participants.keys() if str(k).strip()]\n"
        "    return sorted(ids)\n"
    ),
    "ring_core/journal_event_count.py": (
        "def count_journal_events(events: list[dict]) -> int:\n"
        "    return sum(1 for evt in events if isinstance(evt, dict))\n"
    ),
    "ring_core/room_memory_count.py": (
        "def count_active_room_memories(memories: list[dict], room_id: str) -> int:\n"
        "    rid = (room_id or \"\").strip()\n"
        "    if not rid:\n"
        "        return 0\n"
        "    return sum(\n"
        "        1 for m in memories\n"
        "        if m.get(\"room_id\") == rid and not m.get(\"superseded_by_id\")\n"
        "    )\n"
    ),
    "ring_core/whitespace_collapse.py": (
        "def collapse_whitespace(text: str | None) -> str:\n"
        "    if not text:\n"
        "        return \"\"\n"
        "    return \" \".join(str(text).split())\n"
    ),
    "ops/memories_filtered.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.memory_recent_by_kind_and_room import recent_memories_filtered\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"Show recent active memories by kind and/or room\")\n"
        "    parser.add_argument(\"--kind\", default=None)\n"
        "    parser.add_argument(\"--room\", default=None)\n"
        "    parser.add_argument(\"--limit\", type=int, default=10)\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    memories = []\n"
        "    if state_file.exists():\n"
        "        data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "        memories = data.get(\"memories\") or []\n"
        "    print(json.dumps(recent_memories_filtered(memories, kind=args.kind, room_id=args.room, limit=args.limit), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/participant_ids.py": (
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.relay_participant_ids import list_participant_ids\n\n\n"
        "def main() -> None:\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    participants = {}\n"
        "    if state_file.exists():\n"
        "        data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "        participants = data.get(\"participants\") or {}\n"
        "    print(json.dumps(list_participant_ids(participants), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/room_mem_count.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.room_memory_count import count_active_room_memories\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"Count active memories in a room\")\n"
        "    parser.add_argument(\"--room\", default=\"main-ring\")\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    memories = []\n"
        "    if state_file.exists():\n"
        "        data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "        memories = data.get(\"memories\") or []\n"
        "    print(json.dumps({\"room_id\": args.room, \"active_memories\": count_active_room_memories(memories, args.room)}, indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "docs/BATCH_30_SUMMARY.md": (
        "# Smackdown Ring Batch 30 Summary\n\n"
        "- Adds combined kind/room memory filtering, participant ID listing, journal event counting, room memory counting, and whitespace normalization.\n"
        "- Includes CLI tools under `ops/` and unit test coverage in `test_batch30.py`.\n"
    ),
    "test_batch30.py": (
        "import unittest\n\n\n"
        "from ring_core.journal_event_count import count_journal_events\n"
        "from ring_core.memory_recent_by_kind_and_room import recent_memories_filtered\n"
        "from ring_core.relay_participant_ids import list_participant_ids\n"
        "from ring_core.room_memory_count import count_active_room_memories\n"
        "from ring_core.whitespace_collapse import collapse_whitespace\n\n\n"
        "class TestSmackdownBatch30(unittest.TestCase):\n"
        "    def test_filtered_mems_pids_event_count_room_mem_count_and_whitespace(self) -> None:\n"
        "        mems = [{\"memory_id\": \"m1\", \"kind\": \"rule\", \"room_id\": \"main-ring\", \"summary\": \"Keep local\"}]\n"
        "        got = recent_memories_filtered(mems, kind=\"rule\", room_id=\"main-ring\", limit=5)\n"
        "        self.assertEqual(len(got), 1)\n\n"
        "        pids = list_participant_ids({\"SYS-B\": {}, \"SYS-A\": {}})\n"
        "        self.assertEqual(pids, [\"SYS-A\", \"SYS-B\"])\n\n"
        "        self.assertEqual(count_journal_events([{\"event_type\": \"x\"}, \"bad\"]), 1)\n"
        "        self.assertEqual(count_active_room_memories(mems, \"main-ring\"), 1)\n"
        "        self.assertEqual(collapse_whitespace(\"  a   b\\n\\tc  \"), \"a b c\")\n\n\n"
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

    print(f"WROTE & COMPILED {len(created)} FILES (BATCH 30):")
    for item in created:
        print(f"  - {item}")

    proc = subprocess.run([sys.executable, "-m", "unittest", "discover", "-v"], cwd=ROOT)
    if proc.returncode != 0:
        sys.exit(proc.returncode)


if __name__ == "__main__":
    main()
