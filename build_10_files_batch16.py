from pathlib import Path
import py_compile
import subprocess
import sys

ROOT = Path(__file__).resolve().parent

FILES = {
    "ring_core/memory_context_pack.py": (
        "from ring_core.models import utc_now_iso\n\n\n"
        "def assemble_context_pack(\n"
        "    room_id: str,\n"
        "    memories: list[dict],\n"
        "    max_pinned: int = 15,\n"
        "    max_recent: int = 15,\n"
        ") -> dict:\n"
        "    active = [m for m in memories if m.get(\"room_id\") == room_id and not m.get(\"superseded_by_id\")]\n"
        "    pinned = [dict(m) for m in active if m.get(\"pinned\")][-max(1, int(max_pinned)) :]\n"
        "    recent = [dict(m) for m in active if not m.get(\"pinned\")][-max(1, int(max_recent)) :]\n"
        "    return {\n"
        "        \"room_id\": room_id,\n"
        "        \"generated_at\": utc_now_iso(),\n"
        "        \"pinned\": pinned,\n"
        "        \"recent\": recent,\n"
        "        \"total_active\": len(active),\n"
        "    }\n"
    ),
    "ring_core/handoff_checklist.py": (
        "def build_handoff_items(room_id: str, memories: list[dict]) -> list[str]:\n"
        "    scoped = [m for m in memories if m.get(\"room_id\") == room_id and not m.get(\"superseded_by_id\")]\n"
        "    decisions = [m for m in scoped if m.get(\"kind\") == \"decision\"]\n"
        "    rules = [m for m in scoped if m.get(\"kind\") == \"rule\"]\n"
        "    items: list[str] = []\n"
        "    for r in rules:\n"
        "        items.append(f\"[RULE] {r.get('summary', '')}\")\n"
        "    for d in decisions:\n"
        "        items.append(f\"[DECISION] {d.get('summary', '')}\")\n"
        "    return items\n"
    ),
    "ring_core/backup_inventory.py": (
        "from pathlib import Path\n\n\n"
        "def list_backup_snapshots(backups_dir: Path) -> list[dict]:\n"
        "    if not backups_dir.exists():\n"
        "        return []\n"
        "    rows: list[dict] = []\n"
        "    for p in sorted(backups_dir.glob(\"ring_state_*.json\")):\n"
        "        try:\n"
        "            size = p.stat().st_size\n"
        "        except OSError:\n"
        "            size = 0\n"
        "        rows.append({\"name\": p.name, \"path\": str(p.resolve()), \"size_bytes\": size})\n"
        "    return rows\n"
    ),
    "ring_core/message_search.py": (
        "def search_messages(messages: list[dict], keyword: str, room_id: str | None = None) -> list[dict]:\n"
        "    needle = (keyword or \"\").strip().lower()\n"
        "    if not needle:\n"
        "        return []\n"
        "    out: list[dict] = []\n"
        "    for msg in messages:\n"
        "        if room_id and msg.get(\"room_id\") != room_id:\n"
        "            continue\n"
        "        content = str(msg.get(\"content\") or \"\")\n"
        "        if needle in content.lower():\n"
        "            out.append(dict(msg))\n"
        "    return out\n"
    ),
    "ring_core/safe_json_write.py": (
        "import json\n"
        "from pathlib import Path\n"
        "import tempfile\n\n\n"
        "def write_json_atomic(target: Path, payload: object) -> Path:\n"
        "    target.parent.mkdir(parents=True, exist_ok=True)\n"
        "    data = json.dumps(payload, indent=2, ensure_ascii=False)\n"
        "    with tempfile.NamedTemporaryFile(\"w\", encoding=\"utf-8\", dir=target.parent, delete=False) as tf:\n"
        "        tf.write(data)\n"
        "        tmp_name = tf.name\n"
        "    Path(tmp_name).replace(target)\n"
        "    return target\n"
    ),
    "ops/context_pack.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.memory_context_pack import assemble_context_pack\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"Assemble a pinned + recent context pack for a room\")\n"
        "    parser.add_argument(\"--room\", default=\"main-ring\")\n"
        "    parser.add_argument(\"--max-pinned\", type=int, default=15)\n"
        "    parser.add_argument(\"--max-recent\", type=int, default=15)\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    memories = []\n"
        "    if state_file.exists():\n"
        "        data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "        memories = data.get(\"memories\") or []\n"
        "    pack = assemble_context_pack(args.room, memories, max_pinned=args.max_pinned, max_recent=args.max_recent)\n"
        "    print(json.dumps(pack, indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/backup_list.py": (
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.backup_inventory import list_backup_snapshots\n\n\n"
        "def main() -> None:\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    print(json.dumps(list_backup_snapshots(root / \"backups\"), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/msg_search.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.message_search import search_messages\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"Search room messages by keyword\")\n"
        "    parser.add_argument(\"--keyword\", required=True)\n"
        "    parser.add_argument(\"--room\", default=None)\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    messages = []\n"
        "    if state_file.exists():\n"
        "        data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "        messages = data.get(\"messages\") or []\n"
        "    print(json.dumps(search_messages(messages, args.keyword, room_id=args.room), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "docs/MEMORY_LIFECYCLE.md": (
        "# Smackdown Ring Memory Lifecycle\n\n"
        "1. **Commit**: Store `fact`, `decision`, `rule`, `checkpoint`, or `challenge_outcome` memories with optional tags and pinning.\n"
        "2. **Supersede**: Link outdated entries to newer replacements so lineage stays intact while active recall favors current truths.\n"
        "3. **Compact & Checkpoint**: Roll up room or thread history into durable checkpoints when context grows.\n"
    ),
    "test_batch16.py": (
        "from pathlib import Path\n"
        "import tempfile\n"
        "import unittest\n\n\n"
        "from ring_core.backup_inventory import list_backup_snapshots\n"
        "from ring_core.handoff_checklist import build_handoff_items\n"
        "from ring_core.memory_context_pack import assemble_context_pack\n"
        "from ring_core.message_search import search_messages\n"
        "from ring_core.safe_json_write import write_json_atomic\n\n\n"
        "class TestSmackdownBatch16(unittest.TestCase):\n"
        "    def test_context_pack_checklist_backups_search_and_atomic_write(self) -> None:\n"
        "        mems = [\n"
        "            {\"memory_id\": \"m1\", \"room_id\": \"main-ring\", \"kind\": \"rule\", \"summary\": \"No API keys needed\", \"pinned\": True},\n"
        "            {\"memory_id\": \"m2\", \"room_id\": \"main-ring\", \"kind\": \"decision\", \"summary\": \"Use JSONL + atomic JSON\", \"pinned\": False},\n"
        "        ]\n"
        "        pack = assemble_context_pack(\"main-ring\", mems)\n"
        "        self.assertEqual(len(pack[\"pinned\"]), 1)\n"
        "        self.assertEqual(len(pack[\"recent\"]), 1)\n\n"
        "        items = build_handoff_items(\"main-ring\", mems)\n"
        "        self.assertEqual(len(items), 2)\n\n"
        "        msgs = [{\"room_id\": \"main-ring\", \"content\": \"Journal replay succeeded\"}]\n"
        "        self.assertEqual(len(search_messages(msgs, \"replay\")), 1)\n\n"
        "        with tempfile.TemporaryDirectory() as tmp:\n"
        "            bdir = Path(tmp) / \"backups\"\n"
        "            bdir.mkdir()\n"
        "            (bdir / \"ring_state_20261203T000000Z_x.json\").write_text(\"{}\", encoding=\"utf-8\")\n"
        "            self.assertEqual(len(list_backup_snapshots(bdir)), 1)\n\n"
        "            out = Path(tmp) / \"nested\" / \"out.json\"\n"
        "            write_json_atomic(out, {\"ok\": True})\n"
        "            self.assertTrue(out.exists())\n\n\n"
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

    print(f"WROTE & COMPILED {len(created)} FILES (BATCH 16):")
    for item in created:
        print(f"  - {item}")

    proc = subprocess.run([sys.executable, "-m", "unittest", "discover", "-v"], cwd=ROOT)
    if proc.returncode != 0:
        sys.exit(proc.returncode)


if __name__ == "__main__":
    main()
