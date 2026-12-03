from pathlib import Path
import py_compile
import subprocess
import sys

ROOT = Path(__file__).resolve().parent

FILES = {
    "ring_core/memory_superseded_list.py": (
        "def list_superseded_memories(memories: list[dict], room_id: str | None = None) -> list[dict]:\n"
        "    out: list[dict] = []\n"
        "    for m in memories:\n"
        "        if not m.get(\"superseded_by_id\"):\n"
        "            continue\n"
        "        if room_id and m.get(\"room_id\") != room_id:\n"
        "            continue\n"
        "        out.append(dict(m))\n"
        "    return out\n"
    ),
    "ring_core/relay_ack_summary.py": (
        "def summarize_relay_acks(acks: list[dict]) -> dict:\n"
        "    total = len(acks)\n"
        "    acked = sum(1 for a in acks if a.get(\"acked\") or a.get(\"status\") in (\"ack\", \"acked\", \"ok\"))\n"
        "    pending = total - acked\n"
        "    return {\"total\": total, \"acked\": acked, \"pending\": pending}\n"
    ),
    "ring_core/journal_first_event.py": (
        "def get_first_journal_event(events: list[dict]) -> dict | None:\n"
        "    for evt in events:\n"
        "        if isinstance(evt, dict):\n"
        "            return dict(evt)\n"
        "    return None\n"
    ),
    "ring_core/memory_pin_counts.py": (
        "def pinned_vs_unpinned(memories: list[dict], room_id: str | None = None) -> dict[str, int]:\n"
        "    active = [\n"
        "        m for m in memories\n"
        "        if not m.get(\"superseded_by_id\") and (room_id is None or m.get(\"room_id\") == room_id)\n"
        "    ]\n"
        "    pinned = sum(1 for m in active if m.get(\"pinned\"))\n"
        "    unpinned = len(active) - pinned\n"
        "    return {\"active_total\": len(active), \"pinned\": pinned, \"unpinned\": unpinned}\n"
    ),
    "ring_core/list_reverse_safe.py": (
        "from typing import TypeVar\n\n\n"
        "T = TypeVar(\"T\")\n\n\n"
        "def reversed_copy(items: list[T]) -> list[T]:\n"
        "    return list(reversed(items))\n"
    ),
    "ops/superseded_list.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.memory_superseded_list import list_superseded_memories\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"List superseded memories\")\n"
        "    parser.add_argument(\"--room\", default=None)\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    memories = []\n"
        "    if state_file.exists():\n"
        "        data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "        memories = data.get(\"memories\") or []\n"
        "    print(json.dumps(list_superseded_memories(memories, room_id=args.room), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/first_journal_event.py": (
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.journal_first_event import get_first_journal_event\n\n\n"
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
        "    print(json.dumps(get_first_journal_event(events), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/pin_counts.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.memory_pin_counts import pinned_vs_unpinned\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"Show pinned vs unpinned active memory counts\")\n"
        "    parser.add_argument(\"--room\", default=None)\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    memories = []\n"
        "    if state_file.exists():\n"
        "        data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "        memories = data.get(\"memories\") or []\n"
        "    print(json.dumps(pinned_vs_unpinned(memories, room_id=args.room), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "docs/TERMUX_OPERATIONS.md": (
        "# Smackdown Ring on Termux\n\n"
        "- Keep the repository and virtual environment inside `~/smackdown-ring`.\n"
        "- Use atomic writes and append-only JSONL journaling so unexpected shell interruptions never lose state.\n"
        "- Run `bash ops/verify_ring.sh` regularly after applying batches or edits.\n"
    ),
    "test_batch27.py": (
        "import unittest\n\n\n"
        "from ring_core.journal_first_event import get_first_journal_event\n"
        "from ring_core.list_reverse_safe import reversed_copy\n"
        "from ring_core.memory_pin_counts import pinned_vs_unpinned\n"
        "from ring_core.memory_superseded_list import list_superseded_memories\n"
        "from ring_core.relay_ack_summary import summarize_relay_acks\n\n\n"
        "class TestSmackdownBatch27(unittest.TestCase):\n"
        "    def test_superseded_acks_first_event_pin_counts_and_reverse(self) -> None:\n"
        "        mems = [\n"
        "            {\"memory_id\": \"m1\", \"room_id\": \"main-ring\", \"pinned\": True, \"superseded_by_id\": \"m2\"},\n"
        "            {\"memory_id\": \"m2\", \"room_id\": \"main-ring\", \"pinned\": False},\n"
        "        ]\n"
        "        sup = list_superseded_memories(mems, room_id=\"main-ring\")\n"
        "        self.assertEqual(len(sup), 1)\n\n"
        "        acks = summarize_relay_acks([{\"acked\": True}, {\"acked\": False}])\n"
        "        self.assertEqual(acks[\"acked\"], 1)\n"
        "        self.assertEqual(acks[\"pending\"], 1)\n\n"
        "        first = get_first_journal_event([{\"event_type\": \"init\"}, {\"event_type\": \"next\"}])\n"
        "        self.assertEqual(first[\"event_type\"], \"init\")\n\n"
        "        pc = pinned_vs_unpinned(mems, room_id=\"main-ring\")\n"
        "        self.assertEqual(pc[\"active_total\"], 1)\n"
        "        self.assertEqual(pc[\"unpinned\"], 1)\n\n"
        "        self.assertEqual(reversed_copy([1, 2, 3]), [3, 2, 1])\n\n\n"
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

    print(f"WROTE & COMPILED {len(created)} FILES (BATCH 27):")
    for item in created:
        print(f"  - {item}")

    proc = subprocess.run([sys.executable, "-m", "unittest", "discover", "-v"], cwd=ROOT)
    if proc.returncode != 0:
        sys.exit(proc.returncode)


if __name__ == "__main__":
    main()
