from pathlib import Path
import py_compile
import subprocess
import sys

ROOT = Path(__file__).resolve().parent

FILES = {
    "ring_core/memory_recent_unpinned.py": (
        "def recent_unpinned_memories(memories: list[dict], room_id: str | None = None, limit: int = 10) -> list[dict]:\n"
        "    safe_limit = max(1, int(limit))\n"
        "    matched = [\n"
        "        dict(m) for m in memories\n"
        "        if not m.get(\"pinned\")\n"
        "        and not m.get(\"superseded_by_id\")\n"
        "        and (room_id is None or m.get(\"room_id\") == room_id)\n"
        "    ]\n"
        "    return matched[-safe_limit:]\n"
    ),
    "ring_core/relay_target_filter_mode.py": (
        "def targets_by_mode(participants: dict[str, dict], mode: str) -> list[str]:\n"
        "    wanted = (mode or \"\").strip().lower()\n"
        "    if not wanted:\n"
        "        return []\n"
        "    out: list[str] = []\n"
        "    for pid, rec in participants.items():\n"
        "        if not isinstance(rec, dict):\n"
        "            continue\n"
        "        pmode = str(rec.get(\"mode\") or \"\").strip().lower()\n"
        "        if pmode == wanted:\n"
        "            out.append(str(pid))\n"
        "    return sorted(out)\n"
    ),
    "ring_core/journal_type_set.py": (
        "def distinct_event_types(events: list[dict]) -> list[str]:\n"
        "    types = {\n"
        "        str(evt[\"event_type\"]).strip()\n"
        "        for evt in events\n"
        "        if isinstance(evt, dict) and str(evt.get(\"event_type\") or \"\").strip()\n"
        "    }\n"
        "    return sorted(types)\n"
    ),
    "ring_core/room_latest_message.py": (
        "def latest_room_message(messages: list[dict], room_id: str) -> dict | None:\n"
        "    for msg in reversed(messages):\n"
        "        if isinstance(msg, dict) and msg.get(\"room_id\") == room_id:\n"
        "            return dict(msg)\n"
        "    return None\n"
    ),
    "ring_core/dict_key_filter.py": (
        "def pick_dict_keys(source: dict, keys: list[str]) -> dict:\n"
        "    return {k: source[k] for k in keys if k in source}\n"
    ),
    "ops/unpinned_recent.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.memory_recent_unpinned import recent_unpinned_memories\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"Show recent active unpinned memories\")\n"
        "    parser.add_argument(\"--room\", default=None)\n"
        "    parser.add_argument(\"--limit\", type=int, default=10)\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    memories = []\n"
        "    if state_file.exists():\n"
        "        data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "        memories = data.get(\"memories\") or []\n"
        "    print(json.dumps(recent_unpinned_memories(memories, room_id=args.room, limit=args.limit), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/event_type_list.py": (
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.journal_type_set import distinct_event_types\n\n\n"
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
        "    print(json.dumps(distinct_event_types(events), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/room_latest_msg.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.room_latest_message import latest_room_message\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"Show latest message in a room\")\n"
        "    parser.add_argument(\"--room\", default=\"main-ring\")\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    messages = []\n"
        "    if state_file.exists():\n"
        "        data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "        messages = data.get(\"messages\") or []\n"
        "    print(json.dumps(latest_room_message(messages, args.room), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "docs/INTEGRATION_GUIDE.md": (
        "# Smackdown Ring Integration Guide\n\n"
        "- Import pure state/memory/relay helpers from `ring_core` so `app.py` and `relay_cli.py` stay clean and easy to test.\n"
        "- Add thin CLI wrappers under `ops/` for repeatable diagnostics and operator workflows.\n"
        "- Keep unit tests in `test_batchN.py` aligned with helper behavior.\n"
    ),
    "test_batch28.py": (
        "import unittest\n\n\n"
        "from ring_core.dict_key_filter import pick_dict_keys\n"
        "from ring_core.journal_type_set import distinct_event_types\n"
        "from ring_core.memory_recent_unpinned import recent_unpinned_memories\n"
        "from ring_core.relay_target_filter_mode import targets_by_mode\n"
        "from ring_core.room_latest_message import latest_room_message\n\n\n"
        "class TestSmackdownBatch28(unittest.TestCase):\n"
        "    def test_unpinned_mode_targets_event_types_latest_msg_and_pick_keys(self) -> None:\n"
        "        mems = [{\"memory_id\": \"m1\", \"room_id\": \"main-ring\", \"pinned\": False}]\n"
        "        unp = recent_unpinned_memories(mems, room_id=\"main-ring\", limit=5)\n"
        "        self.assertEqual(len(unp), 1)\n\n"
        "        targs = targets_by_mode({\"A\": {\"mode\": \"local\"}, \"B\": {\"mode\": \"remote\"}}, \"local\")\n"
        "        self.assertEqual(targs, [\"A\"])\n\n"
        "        etypes = distinct_event_types([{\"event_type\": \"b\"}, {\"event_type\": \"a\"}, {\"event_type\": \"a\"}])\n"
        "        self.assertEqual(etypes, [\"a\", \"b\"])\n\n"
        "        msgs = [{\"room_id\": \"main-ring\", \"content\": \"first\"}, {\"room_id\": \"main-ring\", \"content\": \"second\"}]\n"
        "        last = latest_room_message(msgs, \"main-ring\")\n"
        "        self.assertEqual(last[\"content\"], \"second\")\n\n"
        "        picked = pick_dict_keys({\"a\": 1, \"b\": 2, \"c\": 3}, [\"a\", \"c\", \"missing\"])\n"
        "        self.assertEqual(picked, {\"a\": 1, \"c\": 3})\n\n\n"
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

    print(f"WROTE & COMPILED {len(created)} FILES (BATCH 28):")
    for item in created:
        print(f"  - {item}")

    proc = subprocess.run([sys.executable, "-m", "unittest", "discover", "-v"], cwd=ROOT)
    if proc.returncode != 0:
        sys.exit(proc.returncode)


if __name__ == "__main__":
    main()
