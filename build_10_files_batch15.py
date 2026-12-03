from pathlib import Path
import py_compile
import subprocess
import sys

ROOT = Path(__file__).resolve().parent

FILES = {
    "ring_core/memory_dedup_exact.py": (
        "def deduplicate_exact_memories(memories: list[dict]) -> tuple[list[dict], int]:\n"
        "    seen_keys: set[tuple[str, str, str]] = set()\n"
        "    out: list[dict] = []\n"
        "    removed = 0\n"
        "    for m in memories:\n"
        "        room = str(m.get(\"room_id\") or \"main-ring\")\n"
        "        kind = str(m.get(\"kind\") or \"fact\")\n"
        "        summary = \" \".join(str(m.get(\"summary\") or \"\").strip().split())\n"
        "        key = (room, kind, summary)\n"
        "        if summary and key in seen_keys:\n"
        "            removed += 1\n"
        "            continue\n"
        "        if summary:\n"
        "            seen_keys.add(key)\n"
        "        out.append(dict(m))\n"
        "    return out, removed\n"
    ),
    "ring_core/room_briefing.py": (
        "from ring_core.models import utc_now_iso\n\n\n"
        "def render_full_room_briefing(room_id: str, memories: list[dict], messages: list[dict]) -> str:\n"
        "    r_mem = [m for m in memories if m.get(\"room_id\") == room_id and not m.get(\"superseded_by_id\")]\n"
        "    r_msg = [x for x in messages if x.get(\"room_id\") == room_id]\n"
        "    pinned = [m for m in r_mem if m.get(\"pinned\")]\n"
        "    lines = [\n"
        "        f\"# ROOM BRIEFING: {room_id}\",\n"
        "        f\"Generated: {utc_now_iso()}\",\n"
        "        f\"Active Memories: {len(r_mem)} | Pinned: {len(pinned)} | Messages: {len(r_msg)}\",\n"
        "        \"\",\n"
        "        \"## Pinned Memories\",\n"
        "    ]\n"
        "    for p in pinned:\n"
        "        lines.append(f\"- [{p.get('kind', 'fact')}] {p.get('summary', '')}\")\n"
        "    if not pinned:\n"
        "        lines.append(\"- (none)\")\n"
        "    lines.append(\"\")\n"
        "    lines.append(\"## Recent Messages\")\n"
        "    for msg in r_msg[-5:]:\n"
        "        lines.append(f\"- {msg.get('author_id', 'unknown')}: {str(msg.get('content', ''))[:160]}\")\n"
        "    if not r_msg:\n"
        "        lines.append(\"- (none)\")\n"
        "    return \"\\n\".join(lines)\n"
    ),
    "ring_core/state_validator.py": (
        "def check_memory_records(memories: list[dict]) -> dict:\n"
        "    missing_id = 0\n"
        "    missing_summary = 0\n"
        "    broken_supersedes = 0\n"
        "    known_ids = {str(m.get(\"memory_id\")) for m in memories if m.get(\"memory_id\")}\n"
        "    for m in memories:\n"
        "        if not m.get(\"memory_id\"):\n"
        "            missing_id += 1\n"
        "        if not str(m.get(\"summary\") or \"\").strip():\n"
        "            missing_summary += 1\n"
        "        sup_by = m.get(\"superseded_by_id\")\n"
        "        if sup_by and str(sup_by) not in known_ids:\n"
        "            broken_supersedes += 1\n"
        "    return {\n"
        "        \"total_memories\": len(memories),\n"
        "        \"missing_id\": missing_id,\n"
        "        \"missing_summary\": missing_summary,\n"
        "        \"broken_supersedes\": broken_supersedes,\n"
        "        \"clean\": (missing_id == 0 and missing_summary == 0 and broken_supersedes == 0),\n"
        "    }\n"
    ),
    "ring_core/relay_filter.py": (
        "def filter_relay_targets(targets: list[str], active_participant_ids: set[str] | None = None) -> list[str]:\n"
        "    seen: set[str] = set()\n"
        "    out: list[str] = []\n"
        "    for raw in targets:\n"
        "        if not isinstance(raw, str):\n"
        "            continue\n"
        "        pid = raw.strip()\n"
        "        if not pid or pid in seen:\n"
        "            continue\n"
        "        if active_participant_ids is not None and pid not in active_participant_ids:\n"
        "            continue\n"
        "        seen.add(pid)\n"
        "        out.append(pid)\n"
        "    return out\n"
    ),
    "ring_core/audit_tail.py": (
        "import json\n"
        "from pathlib import Path\n\n\n"
        "def read_recent_journal_lines(journal_path: Path, limit: int = 25) -> list[dict]:\n"
        "    safe_limit = max(1, int(limit))\n"
        "    if not journal_path.exists():\n"
        "        return []\n"
        "    rows: list[dict] = []\n"
        "    for line in journal_path.read_text(encoding=\"utf-8\").splitlines()[-safe_limit:]:\n"
        "        if not line.strip():\n"
        "            continue\n"
        "        try:\n"
        "            obj = json.loads(line)\n"
        "            if isinstance(obj, dict):\n"
        "                rows.append(obj)\n"
        "        except json.JSONDecodeError:\n"
        "            continue\n"
        "    return rows\n"
    ),
    "ops/room_brief.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.room_briefing import render_full_room_briefing\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"Render full room briefing\")\n"
        "    parser.add_argument(\"--room\", default=\"main-ring\")\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    data = json.loads(state_file.read_text(encoding=\"utf-8\")) if state_file.exists() else {}\n"
        "    print(render_full_room_briefing(args.room, data.get(\"memories\") or [], data.get(\"messages\") or []))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/memory_audit.py": (
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.state_validator import check_memory_records\n\n\n"
        "def main() -> None:\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    memories = []\n"
        "    if state_file.exists():\n"
        "        data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "        memories = data.get(\"memories\") or []\n"
        "    print(json.dumps(check_memory_records(memories), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/journal_tail.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.audit_tail import read_recent_journal_lines\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"Show recent journal events\")\n"
        "    parser.add_argument(\"--limit\", type=int, default=20)\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    print(json.dumps(read_recent_journal_lines(root / \"ring_journal.jsonl\", limit=args.limit), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "docs/ARCHITECTURE_OVERVIEW.md": (
        "# Smackdown Ring Architecture Overview\n\n"
        "- **Core Persistence (`ring_core/store.py`)**: Thread-safe `RingStore` backed by `ring_journal.jsonl`, atomic `ring_state.json` snapshots with SHA-256 verification, and rolling backups.\n"
        "- **Durable Memory Vault**: Supports typed entries (`fact`, `decision`, `rule`, `checkpoint`, `challenge_outcome`), pinning, supersession chains, compaction, and room/thread digests.\n"
        "- **Zero External Key Dependency**: Runs locally in Python with standard tooling and Termux compatibility.\n"
    ),
    "test_batch15.py": (
        "from pathlib import Path\n"
        "import tempfile\n"
        "import unittest\n\n\n"
        "from ring_core.audit_tail import read_recent_journal_lines\n"
        "from ring_core.memory_dedup_exact import deduplicate_exact_memories\n"
        "from ring_core.relay_filter import filter_relay_targets\n"
        "from ring_core.room_briefing import render_full_room_briefing\n"
        "from ring_core.state_validator import check_memory_records\n\n\n"
        "class TestSmackdownBatch15(unittest.TestCase):\n"
        "    def test_dedup_briefing_validator_relay_filter_and_tail(self) -> None:\n"
        "        mems = [\n"
        "            {\"memory_id\": \"m1\", \"room_id\": \"main-ring\", \"kind\": \"rule\", \"summary\": \"Keep journal\", \"pinned\": True},\n"
        "            {\"memory_id\": \"m2\", \"room_id\": \"main-ring\", \"kind\": \"rule\", \"summary\": \"Keep journal\", \"pinned\": True},\n"
        "        ]\n"
        "        deduped, removed = deduplicate_exact_memories(mems)\n"
        "        self.assertEqual(removed, 1)\n"
        "        self.assertEqual(len(deduped), 1)\n\n"
        "        brief = render_full_room_briefing(\"main-ring\", deduped, [])\n"
        "        self.assertIn(\"ROOM BRIEFING: main-ring\", brief)\n\n"
        "        chk = check_memory_records(deduped)\n"
        "        self.assertTrue(chk[\"clean\"])\n\n"
        "        targets = filter_relay_targets([\"A\", \"B\", \"A\"], active_participant_ids={\"A\"})\n"
        "        self.assertEqual(targets, [\"A\"])\n\n"
        "        with tempfile.TemporaryDirectory() as tmp:\n"
        "            jp = Path(tmp) / \"j.jsonl\"\n"
        "            jp.write_text('{\"event_type\":\"ok\"}\\n', encoding=\"utf-8\")\n"
        "            self.assertEqual(len(read_recent_journal_lines(jp, limit=5)), 1)\n\n\n"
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

    print(f"WROTE & COMPILED {len(created)} FILES (BATCH 15):")
    for item in created:
        print(f"  - {item}")

    proc = subprocess.run([sys.executable, "-m", "unittest", "discover", "-v"], cwd=ROOT)
    if proc.returncode != 0:
        sys.exit(proc.returncode)


if __name__ == "__main__":
    main()
