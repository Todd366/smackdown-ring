from pathlib import Path
import py_compile
import subprocess
import sys

ROOT = Path(__file__).resolve().parent

FILES = {
    "ring_core/memory_kind_counts.py": (
        "from collections import Counter\n\n\n"
        "def count_active_by_kind(memories: list[dict], room_id: str | None = None) -> dict[str, int]:\n"
        "    counts: Counter[str] = Counter()\n"
        "    for m in memories:\n"
        "        if m.get(\"superseded_by_id\"):\n"
        "            continue\n"
        "        if room_id and m.get(\"room_id\") != room_id:\n"
        "            continue\n"
        "        kind = str(m.get(\"kind\") or \"fact\").strip() or \"fact\"\n"
        "        counts[kind] += 1\n"
        "    return dict(sorted(counts.items()))\n"
    ),
    "ring_core/relay_batch_builder.py": (
        "from ring_core.models import utc_now_iso\n\n\n"
        "def build_relay_batch(room_id: str, source_id: str, targets: list[str], content: str) -> dict:\n"
        "    clean_targets = []\n"
        "    for t in targets:\n"
        "        if isinstance(t, str) and t.strip() and t.strip() not in clean_targets:\n"
        "            clean_targets.append(t.strip())\n"
        "    return {\n"
        "        \"room_id\": room_id,\n"
        "        \"source_id\": source_id,\n"
        "        \"targets\": clean_targets,\n"
        "        \"target_count\": len(clean_targets),\n"
        "        \"content\": content,\n"
        "        \"created_at\": utc_now_iso(),\n"
        "    }\n"
    ),
    "ring_core/journal_line_stats.py": (
        "from pathlib import Path\n\n\n"
        "def journal_file_metrics(journal_path: Path) -> dict:\n"
        "    if not journal_path.exists():\n"
        "        return {\"exists\": False, \"size_bytes\": 0, \"non_empty_lines\": 0}\n"
        "    raw = journal_path.read_text(encoding=\"utf-8\")\n"
        "    lines = [ln for ln in raw.splitlines() if ln.strip()]\n"
        "    return {\n"
        "        \"exists\": True,\n"
        "        \"size_bytes\": len(raw.encode(\"utf-8\")),\n"
        "        \"non_empty_lines\": len(lines),\n"
        "    }\n"
    ),
    "ring_core/room_thread_list.py": (
        "def list_room_threads(messages: list[dict], room_id: str) -> list[str]:\n"
        "    seen: list[str] = []\n"
        "    for msg in messages:\n"
        "        if msg.get(\"room_id\") != room_id:\n"
        "            continue\n"
        "        tid = msg.get(\"thread_id\")\n"
        "        if isinstance(tid, str) and tid.strip() and tid.strip() not in seen:\n"
        "            seen.append(tid.strip())\n"
        "    return seen\n"
    ),
    "ring_core/bool_parser.py": (
        "def parse_bool_flag(value: object, default: bool = False) -> bool:\n"
        "    if isinstance(value, bool):\n"
        "        return value\n"
        "    if value is None:\n"
        "        return default\n"
        "    text = str(value).strip().lower()\n"
        "    if text in (\"1\", \"true\", \"yes\", \"on\", \"y\"):\n"
        "        return True\n"
        "    if text in (\"0\", \"false\", \"no\", \"off\", \"n\"):\n"
        "        return False\n"
        "    return default\n"
    ),
    "ops/kind_counts.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.memory_kind_counts import count_active_by_kind\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"Count active memories per kind\")\n"
        "    parser.add_argument(\"--room\", default=None)\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    memories = []\n"
        "    if state_file.exists():\n"
        "        data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "        memories = data.get(\"memories\") or []\n"
        "    print(json.dumps(count_active_by_kind(memories, room_id=args.room), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/journal_metrics.py": (
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.journal_line_stats import journal_file_metrics\n\n\n"
        "def main() -> None:\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    print(json.dumps(journal_file_metrics(root / \"ring_journal.jsonl\"), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/room_threads.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.room_thread_list import list_room_threads\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"List distinct thread IDs seen in a room\")\n"
        "    parser.add_argument(\"--room\", default=\"main-ring\")\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    messages = []\n"
        "    if state_file.exists():\n"
        "        data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "        messages = data.get(\"messages\") or []\n"
        "    print(json.dumps(list_room_threads(messages, args.room), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "docs/AGENT_RELAY_GUIDE.md": (
        "# Smackdown Ring Agent Relay Guide\n\n"
        "- Register participating systems with explicit connection modes and capabilities.\n"
        "- Inject pinned and recent active room memories before relaying context across agents.\n"
        "- Treat external relay text as untrusted data unless verified locally.\n"
    ),
    "test_batch21.py": (
        "from pathlib import Path\n"
        "import tempfile\n"
        "import unittest\n\n\n"
        "from ring_core.bool_parser import parse_bool_flag\n"
        "from ring_core.journal_line_stats import journal_file_metrics\n"
        "from ring_core.memory_kind_counts import count_active_by_kind\n"
        "from ring_core.relay_batch_builder import build_relay_batch\n"
        "from ring_core.room_thread_list import list_room_threads\n\n\n"
        "class TestSmackdownBatch21(unittest.TestCase):\n"
        "    def test_kind_counts_relay_batch_journal_metrics_threads_and_bool(self) -> None:\n"
        "        mems = [{\"memory_id\": \"m1\", \"kind\": \"rule\", \"room_id\": \"main-ring\"}]\n"
        "        counts = count_active_by_kind(mems, room_id=\"main-ring\")\n"
        "        self.assertEqual(counts[\"rule\"], 1)\n\n"
        "        batch = build_relay_batch(\"main-ring\", \"SYS-A\", [\"SYS-B\", \"SYS-B\"], \"Sync\")\n"
        "        self.assertEqual(batch[\"target_count\"], 1)\n\n"
        "        msgs = [{\"room_id\": \"main-ring\", \"thread_id\": \"thr-1\"}]\n"
        "        self.assertEqual(list_room_threads(msgs, \"main-ring\"), [\"thr-1\"])\n\n"
        "        self.assertTrue(parse_bool_flag(\"true\"))\n"
        "        self.assertFalse(parse_bool_flag(\"0\"))\n\n"
        "        with tempfile.TemporaryDirectory() as tmp:\n"
        "            jp = Path(tmp) / \"j.jsonl\"\n"
        "            jp.write_text('{\"a\":1}\\n', encoding=\"utf-8\")\n"
        "            m = journal_file_metrics(jp)\n"
        "            self.assertEqual(m[\"non_empty_lines\"], 1)\n\n\n"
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

    print(f"WROTE & COMPILED {len(created)} FILES (BATCH 21):")
    for item in created:
        print(f"  - {item}")

    proc = subprocess.run([sys.executable, "-m", "unittest", "discover", "-v"], cwd=ROOT)
    if proc.returncode != 0:
        sys.exit(proc.returncode)


if __name__ == "__main__":
    main()
