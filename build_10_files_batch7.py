from pathlib import Path
import py_compile
import subprocess
import sys

ROOT = Path(__file__).resolve().parent

FILES = {
    "ring_core/memory_aging.py": (
        "def partition_memories_by_pin_and_age(memories: list[dict], recent_unpinned_limit: int = 20) -> dict:\n"
        "    safe_limit = max(1, int(recent_unpinned_limit))\n"
        "    active = [dict(m) for m in memories if not m.get(\"superseded_by_id\")]\n"
        "    pinned = [m for m in active if m.get(\"pinned\")]\n"
        "    unpinned = [m for m in active if not m.get(\"pinned\")]\n"
        "    recent_unpinned = unpinned[-safe_limit:]\n"
        "    aged_unpinned = unpinned[: max(0, len(unpinned) - safe_limit)]\n"
        "    return {\n"
        "        \"pinned\": pinned,\n"
        "        \"recent_unpinned\": recent_unpinned,\n"
        "        \"aged_unpinned\": aged_unpinned,\n"
        "        \"aged_count\": len(aged_unpinned),\n"
        "    }\n"
    ),
    "ring_core/thread_digest.py": (
        "from ring_core.models import utc_now_iso\n\n\n"
        "def build_thread_digest(room_id: str, thread_id: str, messages: list[dict], memories: list[dict]) -> dict:\n"
        "    t_msgs = [\n"
        "        m for m in messages\n"
        "        if m.get(\"room_id\") == room_id and m.get(\"thread_id\") == thread_id\n"
        "    ]\n"
        "    t_mems = [\n"
        "        x for x in memories\n"
        "        if x.get(\"room_id\") == room_id and x.get(\"thread_id\") == thread_id and not x.get(\"superseded_by_id\")\n"
        "    ]\n"
        "    authors = []\n"
        "    for m in t_msgs:\n"
        "        a = m.get(\"author_id\")\n"
        "        if a and a not in authors:\n"
        "            authors.append(a)\n"
        "    return {\n"
        "        \"room_id\": room_id,\n"
        "        \"thread_id\": thread_id,\n"
        "        \"generated_at\": utc_now_iso(),\n"
        "        \"message_count\": len(t_msgs),\n"
        "        \"memory_count\": len(t_mems),\n"
        "        \"participants\": authors,\n"
        "        \"latest_message\": t_msgs[-1].get(\"content\") if t_msgs else None,\n"
        "    }\n"
    ),
    "ring_core/memory_sync.py": (
        "def clone_memories_to_room(memories: list[dict], source_room: str, target_room: str, pinned_only: bool = True) -> tuple[list[dict], int]:\n"
        "    existing_keys = {\n"
        "        (m.get(\"room_id\"), m.get(\"kind\"), str(m.get(\"summary\", \"\")).strip())\n"
        "        for m in memories\n"
        "    }\n"
        "    out = [dict(m) for m in memories]\n"
        "    cloned = 0\n"
        "    for m in memories:\n"
        "        if m.get(\"room_id\") != source_room or m.get(\"superseded_by_id\"):\n"
        "            continue\n"
        "        if pinned_only and not m.get(\"pinned\"):\n"
        "            continue\n"
        "        summary = str(m.get(\"summary\", \"\")).strip()\n"
        "        kind = m.get(\"kind\", \"fact\")\n"
        "        key = (target_room, kind, summary)\n"
        "        if not summary or key in existing_keys:\n"
        "            continue\n"
        "        copy_item = dict(m)\n"
        "        copy_item[\"room_id\"] = target_room\n"
        "        copy_item[\"synced_from_room\"] = source_room\n"
        "        out.append(copy_item)\n"
        "        existing_keys.add(key)\n"
        "        cloned += 1\n"
        "    return out, cloned\n"
    ),
    "ring_core/event_filter.py": (
        "from typing import Optional\n\n\n"
        "def filter_journal_events(events: list[dict], event_type: Optional[str] = None, since_iso: Optional[str] = None) -> list[dict]:\n"
        "    out: list[dict] = []\n"
        "    for evt in events:\n"
        "        if not isinstance(evt, dict):\n"
        "            continue\n"
        "        if event_type and evt.get(\"event_type\") != event_type:\n"
        "            continue\n"
        "        ts = str(evt.get(\"recorded_at\") or \"\")\n"
        "        if since_iso and ts and ts < since_iso:\n"
        "            continue\n"
        "        out.append(dict(evt))\n"
        "    return out\n"
    ),
    "ring_core/session_brief.py": (
        "from ring_core.models import utc_now_iso\n\n\n"
        "def format_quick_brief(room_id: str, memories: list[dict], max_items: int = 8) -> str:\n"
        "    active = [m for m in memories if not m.get(\"superseded_by_id\") and m.get(\"room_id\") == room_id]\n"
        "    pinned = [m for m in active if m.get(\"pinned\")][-max_items:]\n"
        "    lines = [\n"
        "        f\"[QUICK BRIEF | Room: {room_id} | {utc_now_iso()}]\",\n"
        "        f\"Active Memories: {len(active)} | Shown Pinned: {len(pinned)}\",\n"
        "    ]\n"
        "    for item in pinned:\n"
        "        lines.append(f\"* ({item.get('kind', 'fact')}) {item.get('summary', '')}\")\n"
        "    return \"\\n\".join(lines)\n"
    ),
    "ops/thread_report.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.thread_digest import build_thread_digest\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"Show thread digest for a room and thread\")\n"
        "    parser.add_argument(\"--room\", default=\"main-ring\")\n"
        "    parser.add_argument(\"--thread\", required=True)\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    data = json.loads(state_file.read_text(encoding=\"utf-8\")) if state_file.exists() else {}\n"
        "    digest = build_thread_digest(\n"
        "        room_id=args.room,\n"
        "        thread_id=args.thread,\n"
        "        messages=data.get(\"messages\") or [],\n"
        "        memories=data.get(\"memories\") or [],\n"
        "    )\n"
        "    print(json.dumps(digest, indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/aging_report.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.memory_aging import partition_memories_by_pin_and_age\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"Report pinned, recent, and aged unpinned memories\")\n"
        "    parser.add_argument(\"--limit\", type=int, default=20)\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    memories = []\n"
        "    if state_file.exists():\n"
        "        data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "        memories = data.get(\"memories\") or []\n"
        "    part = partition_memories_by_pin_and_age(memories, recent_unpinned_limit=args.limit)\n"
        "    print(json.dumps({\n"
        "        \"pinned_count\": len(part[\"pinned\"]),\n"
        "        \"recent_unpinned_count\": len(part[\"recent_unpinned\"]),\n"
        "        \"aged_unpinned_count\": part[\"aged_count\"],\n"
        "    }, indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/quick_brief.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.session_brief import format_quick_brief\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"Print a quick pinned memory brief for a room\")\n"
        "    parser.add_argument(\"--room\", default=\"main-ring\")\n"
        "    parser.add_argument(\"--max-items\", type=int, default=8)\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    memories = []\n"
        "    if state_file.exists():\n"
        "        data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "        memories = data.get(\"memories\") or []\n"
        "    print(format_quick_brief(args.room, memories, max_items=args.max_items))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "docs/OPERATIONAL_CHECKLIST.md": (
        "# Smackdown Ring Production Readiness Checklist\n\n"
        "- [x] Multi-layer persistence (`ring_journal.jsonl`, `ring_state.json`, `ring_state.sha256`, `backups/`)\n"
        "- [x] Typed persistent memory vault (`fact`, `decision`, `rule`, `checkpoint`, `challenge_outcome`)\n"
        "- [x] Pinning, supersession lineage, room compaction, and session bootstrap\n"
        "- [x] Path traversal confinement, payload limits, request correlation IDs, and JSON error envelopes\n"
        "- [x] Automated unit test suite running cleanly via `python -m unittest discover -v`\n"
    ),
    "test_batch7.py": (
        "import unittest\n\n\n"
        "from ring_core.event_filter import filter_journal_events\n"
        "from ring_core.memory_aging import partition_memories_by_pin_and_age\n"
        "from ring_core.memory_sync import clone_memories_to_room\n"
        "from ring_core.session_brief import format_quick_brief\n"
        "from ring_core.thread_digest import build_thread_digest\n\n\n"
        "class TestSmackdownBatch7(unittest.TestCase):\n"
        "    def test_aging_thread_digest_sync_filter_and_brief(self) -> None:\n"
        "        mems = [\n"
        "            {\"memory_id\": \"m1\", \"room_id\": \"main-ring\", \"thread_id\": \"t1\", \"kind\": \"rule\", \"summary\": \"Pin core rules\", \"pinned\": True, \"created_at\": \"2026-12-01T00:00:00Z\"},\n"
        "            {\"memory_id\": \"m2\", \"room_id\": \"main-ring\", \"thread_id\": \"t1\", \"kind\": \"fact\", \"summary\": \"Note 1\", \"pinned\": False, \"created_at\": \"2026-12-02T00:00:00Z\"},\n"
        "            {\"memory_id\": \"m3\", \"room_id\": \"main-ring\", \"thread_id\": \"t1\", \"kind\": \"fact\", \"summary\": \"Note 2\", \"pinned\": False, \"created_at\": \"2026-12-03T00:00:00Z\"},\n"
        "        ]\n"
        "        aged = partition_memories_by_pin_and_age(mems, recent_unpinned_limit=1)\n"
        "        self.assertEqual(aged[\"aged_count\"], 1)\n\n"
        "        msgs = [{\"room_id\": \"main-ring\", \"thread_id\": \"t1\", \"author_id\": \"SYS-A\", \"content\": \"Starting thread\"}]\n"
        "        td = build_thread_digest(\"main-ring\", \"t1\", msgs, mems)\n"
        "        self.assertEqual(td[\"message_count\"], 1)\n\n"
        "        synced, cloned = clone_memories_to_room(mems, \"main-ring\", \"arch-room\", pinned_only=True)\n"
        "        self.assertEqual(cloned, 1)\n"
        "        self.assertEqual(len(synced), 4)\n\n"
        "        evts = filter_journal_events(\n"
        "            [{\"event_type\": \"memory_committed\", \"recorded_at\": \"2026-12-03T01:00:00Z\"}],\n"
        "            event_type=\"memory_committed\",\n"
        "        )\n"
        "        self.assertEqual(len(evts), 1)\n\n"
        "        brief = format_quick_brief(\"main-ring\", mems)\n"
        "        self.assertIn(\"Pin core rules\", brief)\n\n\n"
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

    print(f"WROTE & COMPILED {len(created)} FILES (BATCH 7):")
    for item in created:
        print(f"  - {item}")

    proc = subprocess.run([sys.executable, "-m", "unittest", "discover", "-v"], cwd=ROOT)
    if proc.returncode != 0:
        sys.exit(proc.returncode)


if __name__ == "__main__":
    main()
