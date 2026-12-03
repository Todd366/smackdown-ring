from pathlib import Path
import py_compile
import subprocess
import sys

ROOT = Path(__file__).resolve().parent

FILES = {
    "ring_core/memory_batch_ops.py": (
        "def select_by_ids(memories: list[dict], memory_ids: list[str]) -> list[dict]:\n"
        "    wanted = [str(x).strip() for x in memory_ids if str(x).strip()]\n"
        "    if not wanted:\n"
        "        return []\n"
        "    by_id = {str(m.get(\"memory_id\")): dict(m) for m in memories if m.get(\"memory_id\")}\n"
        "    return [by_id[mid] for mid in wanted if mid in by_id]\n"
    ),
    "ring_core/room_activity.py": (
        "from typing import Optional\n\n\n"
        "def recent_room_events(messages: list[dict], memories: list[dict], room_id: str, limit: int = 20) -> list[dict]:\n"
        "    safe_limit = max(1, int(limit))\n"
        "    events: list[dict] = []\n"
        "    for m in messages:\n"
        "        if m.get(\"room_id\") == room_id:\n"
        "            events.append({\n"
        "                \"kind\": \"message\",\n"
        "                \"id\": m.get(\"message_id\"),\n"
        "                \"author_id\": m.get(\"author_id\"),\n"
        "                \"timestamp\": m.get(\"created_at\"),\n"
        "                \"summary\": str(m.get(\"content\", \"\"))[:200],\n"
        "            })\n"
        "    for x in memories:\n"
        "        if x.get(\"room_id\") == room_id and not x.get(\"superseded_by_id\"):\n"
        "            events.append({\n"
        "                \"kind\": \"memory\",\n"
        "                \"id\": x.get(\"memory_id\"),\n"
        "                \"author_id\": x.get(\"author_id\"),\n"
        "                \"timestamp\": x.get(\"created_at\"),\n"
        "                \"summary\": str(x.get(\"summary\", \"\"))[:200],\n"
        "            })\n"
        "    return events[-safe_limit:]\n"
    ),
    "ring_core/journal_sequence.py": (
        "def verify_monotonic_journal_ids(events: list[dict]) -> dict:\n"
        "    seen_ids: set[str] = set()\n"
        "    duplicates: list[str] = []\n"
        "    missing_type = 0\n"
        "    for evt in events:\n"
        "        if not isinstance(evt, dict):\n"
        "            continue\n"
        "        if not evt.get(\"event_type\"):\n"
        "            missing_type += 1\n"
        "        eid = evt.get(\"event_id\")\n"
        "        if isinstance(eid, str) and eid.strip():\n"
        "            clean_id = eid.strip()\n"
        "            if clean_id in seen_ids:\n"
        "                duplicates.append(clean_id)\n"
        "            else:\n"
        "                seen_ids.add(clean_id)\n"
        "    return {\n"
        "        \"total_checked\": len(events),\n"
        "        \"unique_event_ids\": len(seen_ids),\n"
        "        \"duplicate_ids\": duplicates,\n"
        "        \"missing_event_type\": missing_type,\n"
        "        \"ok\": (len(duplicates) == 0 and missing_type == 0),\n"
        "    }\n"
    ),
    "ring_core/digest_renderer.py": (
        "def render_room_digest_text(digest: dict) -> str:\n"
        "    room = digest.get(\"room_id\", \"main-ring\")\n"
        "    msgs = digest.get(\"message_count\", 0)\n"
        "    mems = digest.get(\"active_memory_count\", 0)\n"
        "    pins = digest.get(\"pinned_memory_count\", 0)\n"
        "    parts = \", \".join(digest.get(\"participants_seen\") or []) or \"none\"\n"
        "    return (\n"
        "        f\"Room `{room}` | Messages: {msgs} | Active Memories: {mems} \"\n"
        "        f\"(Pinned: {pins}) | Participants: {parts}\"\n"
        "    )\n"
    ),
    "ring_core/env_check.py": (
        "import os\n\n\n"
        "def inspect_ring_environment() -> dict:\n"
        "    keys = (\n"
        "        \"RING_HOST\",\n"
        "        \"RING_PORT\",\n"
        "        \"RING_MAX_UPLOAD_BYTES\",\n"
        "        \"RING_BACKUP_KEEP\",\n"
        "        \"RING_ADMIN_TOKEN\",\n"
        "        \"RING_REQUIRE_ACTIVE_AUTHOR\",\n"
        "    )\n"
        "    return {\n"
        "        k: (\"<set>\" if k == \"RING_ADMIN_TOKEN\" and os.environ.get(k) else os.environ.get(k))\n"
        "        for k in keys\n"
        "    }\n"
    ),
    "ops/room_activity_log.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.room_activity import recent_room_events\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"Show recent message and memory events in a room\")\n"
        "    parser.add_argument(\"--room\", default=\"main-ring\")\n"
        "    parser.add_argument(\"--limit\", type=int, default=20)\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    data = json.loads(state_file.read_text(encoding=\"utf-8\")) if state_file.exists() else {}\n"
        "    events = recent_room_events(\n"
        "        data.get(\"messages\") or [],\n"
        "        data.get(\"memories\") or [],\n"
        "        room_id=args.room,\n"
        "        limit=args.limit,\n"
        "    )\n"
        "    print(json.dumps(events, indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/journal_seq_check.py": (
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.journal_sequence import verify_monotonic_journal_ids\n\n\n"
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
        "    print(json.dumps(verify_monotonic_journal_ids(events), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/env_report.py": (
        "import json\n\n\n"
        "from ring_core.env_check import inspect_ring_environment\n\n\n"
        "def main() -> None:\n"
        "    print(json.dumps(inspect_ring_environment(), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "docs/TERMUX_SETUP.md": (
        "# Running Smackdown Ring in Termux\n\n"
        "1. Enter the project directory and activate the virtual environment (`source .venv/bin/activate`).\n"
        "2. Run `bash ops/verify_ring.sh` to verify compilation and all unit tests.\n"
        "3. Start the hub with `bash ops/start_ring.sh` and interact via `relay_cli.py` or HTTP endpoints.\n"
    ),
    "test_batch13.py": (
        "import unittest\n\n\n"
        "from ring_core.digest_renderer import render_room_digest_text\n"
        "from ring_core.env_check import inspect_ring_environment\n"
        "from ring_core.journal_sequence import verify_monotonic_journal_ids\n"
        "from ring_core.memory_batch_ops import select_by_ids\n"
        "from ring_core.room_activity import recent_room_events\n\n\n"
        "class TestSmackdownBatch13(unittest.TestCase):\n"
        "    def test_select_by_ids_activity_sequence_digest_and_env(self) -> None:\n"
        "        mems = [{\"memory_id\": \"m1\", \"room_id\": \"main-ring\", \"author_id\": \"A\", \"summary\": \"S1\"}]\n"
        "        picked = select_by_ids(mems, [\"m1\", \"missing\"])\n"
        "        self.assertEqual(len(picked), 1)\n\n"
        "        msgs = [{\"message_id\": \"msg1\", \"room_id\": \"main-ring\", \"author_id\": \"A\", \"content\": \"Hi\"}]\n"
        "        evts = recent_room_events(msgs, mems, \"main-ring\", limit=10)\n"
        "        self.assertEqual(len(evts), 2)\n\n"
        "        seq = verify_monotonic_journal_ids([{\"event_id\": \"e1\", \"event_type\": \"init\"}])\n"
        "        self.assertTrue(seq[\"ok\"])\n\n"
        "        line = render_room_digest_text({\n"
        "            \"room_id\": \"main-ring\",\n"
        "            \"message_count\": 1,\n"
        "            \"active_memory_count\": 1,\n"
        "            \"pinned_memory_count\": 0,\n"
        "            \"participants_seen\": [\"A\"],\n"
        "        })\n"
        "        self.assertIn(\"main-ring\", line)\n\n"
        "        env = inspect_ring_environment()\n"
        "        self.assertIn(\"RING_PORT\", env)\n\n\n"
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

    print(f"WROTE & COMPILED {len(created)} FILES (BATCH 13):")
    for item in created:
        print(f"  - {item}")

    proc = subprocess.run([sys.executable, "-m", "unittest", "discover", "-v"], cwd=ROOT)
    if proc.returncode != 0:
        sys.exit(proc.returncode)


if __name__ == "__main__":
    main()
