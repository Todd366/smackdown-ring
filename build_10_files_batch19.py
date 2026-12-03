from pathlib import Path
import py_compile
import subprocess
import sys

ROOT = Path(__file__).resolve().parent

FILES = {
    "ring_core/memory_pin_toggle.py": (
        "def set_memory_pin_state(memories: list[dict], memory_id: str, pinned: bool) -> tuple[list[dict], bool]:\n"
        "    target_id = (memory_id or \"\").strip()\n"
        "    updated = False\n"
        "    out: list[dict] = []\n"
        "    for m in memories:\n"
        "        item = dict(m)\n"
        "        if target_id and item.get(\"memory_id\") == target_id:\n"
        "            item[\"pinned\"] = bool(pinned)\n"
        "            updated = True\n"
        "        out.append(item)\n"
        "    return out, updated\n"
    ),
    "ring_core/room_overview.py": (
        "from ring_core.models import utc_now_iso\n\n\n"
        "def summarize_room(room_id: str, memories: list[dict], messages: list[dict], projects: dict[str, dict]) -> dict:\n"
        "    active_mem = [m for m in memories if m.get(\"room_id\") == room_id and not m.get(\"superseded_by_id\")]\n"
        "    r_msgs = [x for x in messages if x.get(\"room_id\") == room_id]\n"
        "    r_projs = [p for p in projects.values() if p.get(\"room_id\", \"main-ring\") == room_id]\n"
        "    return {\n"
        "        \"room_id\": room_id,\n"
        "        \"generated_at\": utc_now_iso(),\n"
        "        \"active_memories\": len(active_mem),\n"
        "        \"pinned_memories\": sum(1 for m in active_mem if m.get(\"pinned\")),\n"
        "        \"messages\": len(r_msgs),\n"
        "        \"projects\": len(r_projs),\n"
        "    }\n"
    ),
    "ring_core/event_counter.py": (
        "from collections import Counter\n\n\n"
        "def top_event_types(events: list[dict], limit: int = 10) -> list[tuple[str, int]]:\n"
        "    counts: Counter[str] = Counter()\n"
        "    for evt in events:\n"
        "        if isinstance(evt, dict) and evt.get(\"event_type\"):\n"
        "            counts[str(evt[\"event_type\"])] += 1\n"
        "    ordered = sorted(counts.items(), key=lambda pair: (-pair[1], pair[0]))\n"
        "    return ordered[: max(1, int(limit))]\n"
    ),
    "ring_core/memory_lineage_tree.py": (
        "def build_supersession_map(memories: list[dict]) -> dict[str, str]:\n"
        "    mapping: dict[str, str] = {}\n"
        "    for m in memories:\n"
        "        mid = m.get(\"memory_id\")\n"
        "        sup_by = m.get(\"superseded_by_id\")\n"
        "        if isinstance(mid, str) and mid and isinstance(sup_by, str) and sup_by:\n"
        "            mapping[mid] = sup_by\n"
        "    return mapping\n"
    ),
    "ring_core/text_snippet.py": (
        "def make_snippet(text: str | None, max_len: int = 140) -> str:\n"
        "    safe_len = max(10, int(max_len))\n"
        "    clean = \" \".join(str(text or \"\").split())\n"
        "    if len(clean) <= safe_len:\n"
        "        return clean\n"
        "    return clean[: safe_len - 3].rstrip() + \"...\"\n"
    ),
    "ops/room_summary.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.room_overview import summarize_room\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"Summarize a single room\")\n"
        "    parser.add_argument(\"--room\", default=\"main-ring\")\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    data = json.loads(state_file.read_text(encoding=\"utf-8\")) if state_file.exists() else {}\n"
        "    summary = summarize_room(\n"
        "        args.room,\n"
        "        data.get(\"memories\") or [],\n"
        "        data.get(\"messages\") or [],\n"
        "        data.get(\"projects\") or {},\n"
        "    )\n"
        "    print(json.dumps(summary, indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/lineage_map.py": (
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.memory_lineage_tree import build_supersession_map\n\n\n"
        "def main() -> None:\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    memories = []\n"
        "    if state_file.exists():\n"
        "        data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "        memories = data.get(\"memories\") or []\n"
        "    print(json.dumps(build_supersession_map(memories), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/event_types.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.event_counter import top_event_types\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"Show top journal event types\")\n"
        "    parser.add_argument(\"--limit\", type=int, default=15)\n"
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
        "    print(json.dumps(top_event_types(events, limit=args.limit), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "docs/TROUBLESHOOTING.md": (
        "# Smackdown Ring Troubleshooting\n\n"
        "- If `ring_state.json` fails checksum or JSON checks, `RingStore` falls back to rolling backups or replays `ring_journal.jsonl`.\n"
        "- Run `python ops/journal_seq_check.py` and `python ops/replay_check.py` to inspect event log health.\n"
        "- Run `bash ops/verify_ring.sh` to re-verify syntax and all unit tests.\n"
    ),
    "test_batch19.py": (
        "import unittest\n\n\n"
        "from ring_core.event_counter import top_event_types\n"
        "from ring_core.memory_lineage_tree import build_supersession_map\n"
        "from ring_core.memory_pin_toggle import set_memory_pin_state\n"
        "from ring_core.room_overview import summarize_room\n"
        "from ring_core.text_snippet import make_snippet\n\n\n"
        "class TestSmackdownBatch19(unittest.TestCase):\n"
        "    def test_pin_toggle_room_summary_events_lineage_and_snippet(self) -> None:\n"
        "        mems = [{\"memory_id\": \"m1\", \"room_id\": \"main-ring\", \"pinned\": False, \"superseded_by_id\": \"m2\"}]\n"
        "        updated, ok = set_memory_pin_state(mems, \"m1\", True)\n"
        "        self.assertTrue(ok)\n"
        "        self.assertTrue(updated[0][\"pinned\"])\n\n"
        "        smap = build_supersession_map(mems)\n"
        "        self.assertEqual(smap, {\"m1\": \"m2\"})\n\n"
        "        rsum = summarize_room(\"main-ring\", updated, [], {})\n"
        "        self.assertEqual(rsum[\"room_id\"], \"main-ring\")\n\n"
        "        top = top_event_types([{\"event_type\": \"a\"}, {\"event_type\": \"a\"}, {\"event_type\": \"b\"}])\n"
        "        self.assertEqual(top[0], (\"a\", 2))\n\n"
        "        snip = make_snippet(\"Hello   world   from   Smackdown   Ring\", max_len=20)\n"
        "        self.assertLessEqual(len(snip), 20)\n\n\n"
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

    print(f"WROTE & COMPILED {len(created)} FILES (BATCH 19):")
    for item in created:
        print(f"  - {item}")

    proc = subprocess.run([sys.executable, "-m", "unittest", "discover", "-v"], cwd=ROOT)
    if proc.returncode != 0:
        sys.exit(proc.returncode)


if __name__ == "__main__":
    main()
