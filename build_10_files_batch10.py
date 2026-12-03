from pathlib import Path
import py_compile
import subprocess
import sys

ROOT = Path(__file__).resolve().parent

FILES = {
    "ring_core/memory_tags.py": (
        "def normalize_tags(tags: list[str] | None) -> list[str]:\n"
        "    if not tags:\n"
        "        return []\n"
        "    seen: set[str] = set()\n"
        "    out: list[str] = []\n"
        "    for raw in tags:\n"
        "        cleaned = str(raw).strip().lower()\n"
        "        if cleaned and cleaned not in seen:\n"
        "            seen.add(cleaned)\n"
        "            out.append(cleaned)\n"
        "    return out\n\n\n"
        "def top_tags(memories: list[dict], limit: int = 10) -> list[tuple[str, int]]:\n"
        "    counts: dict[str, int] = {}\n"
        "    for m in memories:\n"
        "        if m.get(\"superseded_by_id\"):\n"
        "            continue\n"
        "        for t in normalize_tags(m.get(\"tags\")):\n"
        "            counts[t] = counts.get(t, 0) + 1\n"
        "    ordered = sorted(counts.items(), key=lambda item: (-item[1], item[0]))\n"
        "    return ordered[: max(1, int(limit))]\n"
    ),
    "ring_core/session_continuity.py": (
        "from ring_core.models import utc_now_iso\n\n\n"
        "def build_continuity_anchor(room_id: str, agent_id: str, objective: str, pinned_summaries: list[str]) -> dict:\n"
        "    return {\n"
        "        \"anchor_version\": \"1.0\",\n"
        "        \"room_id\": room_id,\n"
        "        \"agent_id\": agent_id,\n"
        "        \"objective\": objective.strip(),\n"
        "        \"pinned_count\": len(pinned_summaries),\n"
        "        \"pinned_summaries\": [str(s) for s in pinned_summaries],\n"
        "        \"created_at\": utc_now_iso(),\n"
        "    }\n"
    ),
    "ring_core/journal_compactor.py": (
        "import json\n"
        "from pathlib import Path\n\n\n"
        "def compact_journal_file(journal_path: Path, out_path: Path) -> dict:\n"
        "    if not journal_path.exists():\n"
        "        return {\"source_exists\": False, \"kept_events\": 0, \"malformed_skipped\": 0}\n"
        "    kept = []\n"
        "    skipped = 0\n"
        "    for line in journal_path.read_text(encoding=\"utf-8\").splitlines():\n"
        "        if not line.strip():\n"
        "            continue\n"
        "        try:\n"
        "            obj = json.loads(line)\n"
        "        except json.JSONDecodeError:\n"
        "            skipped += 1\n"
        "            continue\n"
        "        if isinstance(obj, dict) and \"event_type\" in obj:\n"
        "            kept.append(json.dumps(obj, ensure_ascii=False))\n"
        "        else:\n"
        "            skipped += 1\n"
        "    out_path.parent.mkdir(parents=True, exist_ok=True)\n"
        "    out_path.write_text((\"\\n\".join(kept) + \"\\n\") if kept else \"\", encoding=\"utf-8\")\n"
        "    return {\"source_exists\": True, \"kept_events\": len(kept), \"malformed_skipped\": skipped}\n"
    ),
    "ring_core/message_filter.py": (
        "from typing import Optional\n\n\n"
        "def filter_messages(messages: list[dict], room_id: Optional[str] = None, author_id: Optional[str] = None, limit: int = 50) -> list[dict]:\n"
        "    out: list[dict] = []\n"
        "    for msg in messages:\n"
        "        if room_id and msg.get(\"room_id\") != room_id:\n"
        "            continue\n"
        "        if author_id and msg.get(\"author_id\") != author_id:\n"
        "            continue\n"
        "        out.append(dict(msg))\n"
        "    return out[-max(1, int(limit)) :]\n"
    ),
    "ring_core/metrics_snapshot.py": (
        "from ring_core.models import utc_now_iso\n\n\n"
        "def capture_metrics(state: dict) -> dict:\n"
        "    memories = state.get(\"memories\") or []\n"
        "    messages = state.get(\"messages\") or []\n"
        "    participants = state.get(\"participants\") or {}\n"
        "    artifacts = state.get(\"artifacts\") or {}\n"
        "    projects = state.get(\"projects\") or {}\n"
        "    return {\n"
        "        \"captured_at\": utc_now_iso(),\n"
        "        \"participants\": len(participants),\n"
        "        \"projects\": len(projects),\n"
        "        \"artifacts\": len(artifacts),\n"
        "        \"messages\": len(messages),\n"
        "        \"memories_total\": len(memories),\n"
        "        \"memories_active\": sum(1 for m in memories if not m.get(\"superseded_by_id\")),\n"
        "        \"memories_pinned\": sum(1 for m in memories if m.get(\"pinned\") and not m.get(\"superseded_by_id\")),\n"
        "    }\n"
    ),
    "ops/tag_report.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.memory_tags import top_tags\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"Show top memory tags\")\n"
        "    parser.add_argument(\"--limit\", type=int, default=15)\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    memories = []\n"
        "    if state_file.exists():\n"
        "        data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "        memories = data.get(\"memories\") or []\n"
        "    print(json.dumps(top_tags(memories, limit=args.limit), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/metrics_dump.py": (
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.metrics_snapshot import capture_metrics\n\n\n"
        "def main() -> None:\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    data = json.loads(state_file.read_text(encoding=\"utf-8\")) if state_file.exists() else {}\n"
        "    print(json.dumps(capture_metrics(data), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/clean_journal.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.journal_compactor import compact_journal_file\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"Write a sanitized copy of ring_journal.jsonl\")\n"
        "    parser.add_argument(\"--out\", required=True)\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    res = compact_journal_file(root / \"ring_journal.jsonl\", Path(args.out))\n"
        "    print(json.dumps(res, indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "docs/CONTINUITY_GUIDE.md": (
        "# Smackdown Ring Multi-Session Continuity Guide\n\n"
        "- Pin critical decisions and rules so new sessions receive them immediately via bootstrap and handoff packs.\n"
        "- Use supersession when rules evolve so stale instructions never conflict with current invariants.\n"
        "- Run `ops/metrics_dump.py` and `ops/verify_ring.sh` regularly to confirm state and journal health.\n"
    ),
    "test_batch10.py": (
        "from pathlib import Path\n"
        "import tempfile\n"
        "import unittest\n\n\n"
        "from ring_core.journal_compactor import compact_journal_file\n"
        "from ring_core.memory_tags import normalize_tags, top_tags\n"
        "from ring_core.message_filter import filter_messages\n"
        "from ring_core.metrics_snapshot import capture_metrics\n"
        "from ring_core.session_continuity import build_continuity_anchor\n\n\n"
        "class TestSmackdownBatch10(unittest.TestCase):\n"
        "    def test_tags_continuity_compactor_messages_and_metrics(self) -> None:\n"
        "        self.assertEqual(normalize_tags([\" Core \", \"core\", \"MEMORY\"]), [\"core\", \"memory\"])\n"
        "        mems = [{\"memory_id\": \"m1\", \"tags\": [\"core\"], \"pinned\": True}]\n"
        "        self.assertEqual(top_tags(mems, limit=5)[0], (\"core\", 1))\n\n"
        "        anchor = build_continuity_anchor(\"main-ring\", \"SYS-A\", \"Keep memory persistent\", [\"Rule 1\"])\n"
        "        self.assertEqual(anchor[\"pinned_count\"], 1)\n\n"
        "        msgs = [{\"room_id\": \"main-ring\", \"author_id\": \"SYS-A\", \"content\": \"hi\"}]\n"
        "        self.assertEqual(len(filter_messages(msgs, room_id=\"main-ring\")), 1)\n\n"
        "        snap = capture_metrics({\"memories\": mems, \"messages\": msgs})\n"
        "        self.assertEqual(snap[\"memories_pinned\"], 1)\n\n"
        "        with tempfile.TemporaryDirectory() as tmp:\n"
        "            src = Path(tmp) / \"j.jsonl\"\n"
        "            dst = Path(tmp) / \"clean.jsonl\"\n"
        "            src.write_text('{\"event_type\":\"x\"}\\nnot-json\\n', encoding=\"utf-8\")\n"
        "            res = compact_journal_file(src, dst)\n"
        "            self.assertEqual(res[\"kept_events\"], 1)\n"
        "            self.assertEqual(res[\"malformed_skipped\"], 1)\n\n\n"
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

    print(f"WROTE & COMPILED {len(created)} FILES (BATCH 10):")
    for item in created:
        print(f"  - {item}")

    proc = subprocess.run([sys.executable, "-m", "unittest", "discover", "-v"], cwd=ROOT)
    if proc.returncode != 0:
        sys.exit(proc.returncode)


if __name__ == "__main__":
    main()
