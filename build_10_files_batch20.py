from pathlib import Path
import py_compile
import subprocess
import sys

ROOT = Path(__file__).resolve().parent

FILES = {
    "ring_core/memory_recent_pinned.py": (
        "def recent_pinned_memories(memories: list[dict], room_id: str | None = None, limit: int = 10) -> list[dict]:\n"
        "    safe_limit = max(1, int(limit))\n"
        "    matched = [\n"
        "        dict(m) for m in memories\n"
        "        if m.get(\"pinned\")\n"
        "        and not m.get(\"superseded_by_id\")\n"
        "        and (room_id is None or m.get(\"room_id\") == room_id)\n"
        "    ]\n"
        "    return matched[-safe_limit:]\n"
    ),
    "ring_core/session_handoff_card.py": (
        "from ring_core.models import utc_now_iso\n\n\n"
        "def build_handoff_card(\n"
        "    room_id: str,\n"
        "    from_agent: str,\n"
        "    to_agent: str,\n"
        "    pinned_count: int,\n"
        "    note: str,\n"
        ") -> dict:\n"
        "    return {\n"
        "        \"room_id\": room_id,\n"
        "        \"from_agent\": from_agent,\n"
        "        \"to_agent\": to_agent,\n"
        "        \"pinned_count\": int(pinned_count),\n"
        "        \"note\": str(note).strip(),\n"
        "        \"created_at\": utc_now_iso(),\n"
        "    }\n"
    ),
    "ring_core/state_counts.py": (
        "def collection_sizes(state: dict) -> dict[str, int]:\n"
        "    return {\n"
        "        \"participants\": len(state.get(\"participants\") or {}),\n"
        "        \"projects\": len(state.get(\"projects\") or {}),\n"
        "        \"artifacts\": len(state.get(\"artifacts\") or {}),\n"
        "        \"messages\": len(state.get(\"messages\") or []),\n"
        "        \"memories\": len(state.get(\"memories\") or []),\n"
        "    }\n"
    ),
    "ring_core/participant_lookup.py": (
        "def get_participant_record(participants: dict[str, dict], participant_id: str) -> dict | None:\n"
        "    pid = (participant_id or \"\").strip()\n"
        "    if not pid or pid not in participants:\n"
        "        return None\n"
        "    rec = dict(participants[pid])\n"
        "    rec.setdefault(\"participant_id\", pid)\n"
        "    return rec\n"
    ),
    "ring_core/slug_helper.py": (
        "import re\n\n\n"
        "def to_safe_slug(value: str, fallback: str = \"item\") -> str:\n"
        "    cleaned = re.sub(r\"[^a-zA-Z0-9_-]+\", \"-\", (value or \"\").strip().lower()).strip(\"-\")\n"
        "    return cleaned or fallback\n"
    ),
    "ops/recent_pins.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.memory_recent_pinned import recent_pinned_memories\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"Show recent active pinned memories\")\n"
        "    parser.add_argument(\"--room\", default=None)\n"
        "    parser.add_argument(\"--limit\", type=int, default=10)\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    memories = []\n"
        "    if state_file.exists():\n"
        "        data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "        memories = data.get(\"memories\") or []\n"
        "    print(json.dumps(recent_pinned_memories(memories, room_id=args.room, limit=args.limit), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/state_counts.py": (
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.state_counts import collection_sizes\n\n\n"
        "def main() -> None:\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    data = json.loads(state_file.read_text(encoding=\"utf-8\")) if state_file.exists() else {}\n"
        "    print(json.dumps(collection_sizes(data), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/participant_show.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.participant_lookup import get_participant_record\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"Show details for one participant\")\n"
        "    parser.add_argument(\"--id\", required=True)\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    participants = {}\n"
        "    if state_file.exists():\n"
        "        data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "        participants = data.get(\"participants\") or {}\n"
        "    print(json.dumps(get_participant_record(participants, args.id), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "docs/BATCH_WORKFLOW.md": (
        "# Smackdown Ring Modular Batch Workflow\n\n"
        "- Each batch script writes modular helpers under `ring_core/`, CLI/ops tools under `ops/`, documentation under `docs/`, and unit tests in `test_batchN.py`.\n"
        "- Every batch compiles all `.py` files and runs `python -m unittest discover -v` to verify zero regressions.\n"
    ),
    "test_batch20.py": (
        "import unittest\n\n\n"
        "from ring_core.memory_recent_pinned import recent_pinned_memories\n"
        "from ring_core.participant_lookup import get_participant_record\n"
        "from ring_core.session_handoff_card import build_handoff_card\n"
        "from ring_core.slug_helper import to_safe_slug\n"
        "from ring_core.state_counts import collection_sizes\n\n\n"
        "class TestSmackdownBatch20(unittest.TestCase):\n"
        "    def test_recent_pins_handoff_card_counts_lookup_and_slug(self) -> None:\n"
        "        mems = [{\"memory_id\": \"m1\", \"room_id\": \"main-ring\", \"pinned\": True}]\n"
        "        pins = recent_pinned_memories(mems, room_id=\"main-ring\", limit=5)\n"
        "        self.assertEqual(len(pins), 1)\n\n"
        "        card = build_handoff_card(\"main-ring\", \"SYS-A\", \"SYS-B\", 1, \"Ready\")\n"
        "        self.assertEqual(card[\"to_agent\"], \"SYS-B\")\n\n"
        "        sizes = collection_sizes({\"memories\": mems})\n"
        "        self.assertEqual(sizes[\"memories\"], 1)\n\n"
        "        rec = get_participant_record({\"SYS-A\": {\"status\": \"active\"}}, \"SYS-A\")\n"
        "        self.assertEqual(rec[\"status\"], \"active\")\n\n"
        "        self.assertEqual(to_safe_slug(\"Main Ring / v1\"), \"main-ring-v1\")\n\n\n"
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

    print(f"WROTE & COMPILED {len(created)} FILES (BATCH 20):")
    for item in created:
        print(f"  - {item}")

    proc = subprocess.run([sys.executable, "-m", "unittest", "discover", "-v"], cwd=ROOT)
    if proc.returncode != 0:
        sys.exit(proc.returncode)


if __name__ == "__main__":
    main()
