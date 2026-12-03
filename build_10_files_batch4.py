from pathlib import Path
import py_compile
import subprocess
import sys

ROOT = Path(__file__).resolve().parent

FILES = {
    "ring_core/memory_recall.py": (
        "from typing import Optional\n\n\n"
        "def rank_memories(memories: list[dict], query: str = \"\", room_id: Optional[str] = None, limit: int = 20) -> list[dict]:\n"
        "    terms = [t.strip().lower() for t in (query or \"\").split() if t.strip()]\n"
        "    scored: list[tuple[int, int, dict]] = []\n"
        "    for idx, m in enumerate(memories):\n"
        "        if m.get(\"superseded_by_id\"):\n"
        "            continue\n"
        "        if room_id and m.get(\"room_id\") != room_id:\n"
        "            continue\n"
        "        score = 0\n"
        "        if m.get(\"pinned\"):\n"
        "            score += 50\n"
        "        if m.get(\"kind\") in (\"rule\", \"decision\", \"checkpoint\"):\n"
        "            score += 15\n"
        "        haystack = \" \".join([\n"
        "            str(m.get(\"summary\", \"\")),\n"
        "            str(m.get(\"kind\", \"\")),\n"
        "            \" \".join(str(t) for t in (m.get(\"tags\") or [])),\n"
        "        ]).lower()\n"
        "        for term in terms:\n"
        "            if term in haystack:\n"
        "                score += 25\n"
        "        if terms and score < 25:\n"
        "            continue\n"
        "        scored.append((score, idx, dict(m)))\n"
        "    scored.sort(key=lambda item: (-item[0], -item[1]))\n"
        "    return [item[2] for item in scored[: max(1, int(limit))]]\n"
    ),
    "ring_core/thread_tracker.py": (
        "from collections import defaultdict\n"
        "from typing import Optional\n\n\n"
        "def summarize_threads(messages: list[dict], room_id: Optional[str] = None) -> list[dict]:\n"
        "    grouped: dict[str, list[dict]] = defaultdict(list)\n"
        "    for msg in messages:\n"
        "        if room_id and msg.get(\"room_id\") != room_id:\n"
        "            continue\n"
        "        tid = msg.get(\"thread_id\") or \"__unthreaded__\"\n"
        "        grouped[tid].append(msg)\n"
        "    out: list[dict] = []\n"
        "    for tid, items in grouped.items():\n"
        "        authors = []\n"
        "        for item in items:\n"
        "            a = item.get(\"author_id\")\n"
        "            if a and a not in authors:\n"
        "                authors.append(a)\n"
        "        out.append({\n"
        "            \"thread_id\": None if tid == \"__unthreaded__\" else tid,\n"
        "            \"message_count\": len(items),\n"
        "            \"participants\": authors,\n"
        "            \"first_message_id\": items[0].get(\"message_id\"),\n"
        "            \"last_message_id\": items[-1].get(\"message_id\"),\n"
        "            \"last_activity_at\": items[-1].get(\"created_at\"),\n"
        "        })\n"
        "    return out\n"
    ),
    "ring_core/portability.py": (
        "import json\n"
        "from pathlib import Path\n\n\n"
        "def export_memory_pack(memories: list[dict], room_id: str | None = None) -> dict:\n"
        "    selected = [\n"
        "        dict(m) for m in memories\n"
        "        if room_id is None or m.get(\"room_id\") == room_id\n"
        "    ]\n"
        "    return {\n"
        "        \"pack_format\": \"smackdown-ring-memory-pack-v1\",\n"
        "        \"room_filter\": room_id,\n"
        "        \"count\": len(selected),\n"
        "        \"memories\": selected,\n"
        "    }\n\n\n"
        "def merge_imported_memories(existing: list[dict], imported_payload: dict) -> tuple[list[dict], int]:\n"
        "    incoming = imported_payload.get(\"memories\") or []\n"
        "    known_ids = {m.get(\"memory_id\") for m in existing if m.get(\"memory_id\")}\n"
        "    merged = [dict(m) for m in existing]\n"
        "    added = 0\n"
        "    for item in incoming:\n"
        "        if not isinstance(item, dict) or not item.get(\"summary\"):\n"
        "            continue\n"
        "        mid = item.get(\"memory_id\")\n"
        "        if mid and mid in known_ids:\n"
        "            continue\n"
        "        entry = dict(item)\n"
        "        if mid:\n"
        "            known_ids.add(mid)\n"
        "        merged.append(entry)\n"
        "        added += 1\n"
        "    return merged, added\n\n\n"
        "def write_pack_file(path: Path, pack: dict) -> Path:\n"
        "    path.parent.mkdir(parents=True, exist_ok=True)\n"
        "    path.write_text(json.dumps(pack, indent=2, ensure_ascii=False), encoding=\"utf-8\")\n"
        "    return path\n"
    ),
    "ring_core/participant_health.py": (
        "from collections import Counter\n\n\n"
        "def summarize_participants(participants: dict[str, dict], messages: list[dict]) -> list[dict]:\n"
        "    msg_counts = Counter(m.get(\"author_id\") for m in messages if m.get(\"author_id\"))\n"
        "    rows: list[dict] = []\n"
        "    for pid, rec in sorted(participants.items()):\n"
        "        rows.append({\n"
        "            \"participant_id\": pid,\n"
        "            \"platform_name\": rec.get(\"platform_name\"),\n"
        "            \"status\": rec.get(\"status\"),\n"
        "            \"connection_mode\": rec.get(\"connection_mode\"),\n"
        "            \"accepts_challenges\": bool(rec.get(\"accepts_challenges\", True)),\n"
        "            \"messages_posted\": msg_counts.get(pid, 0),\n"
        "        })\n"
        "    return rows\n"
    ),
    "ring_core/redact.py": (
        "import re\n\n\n"
        "_SECRET_PATTERNS = [\n"
        "    re.compile(r\"sk-[A-Za-z0-9_-]{12,}\"),\n"
        "    re.compile(r\"AIza[0-9A-Za-z_-]{20,}\"),\n"
        "    re.compile(r\"(?i)(bearer\\s+)[A-Za-z0-9._-]{12,}\"),\n"
        "]\n\n\n"
        "def redact_sensitive_tokens(text: str) -> str:\n"
        "    cleaned = text\n"
        "    for pat in _SECRET_PATTERNS:\n"
        "        cleaned = pat.sub(\"[REDACTED_TOKEN]\", cleaned)\n"
        "    return cleaned\n"
    ),
    "ops/export_memory_pack.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n"
        "from ring_core.portability import export_memory_pack, write_pack_file\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"Export portable Smackdown Ring memory pack\")\n"
        "    parser.add_argument(\"--room\", default=None)\n"
        "    parser.add_argument(\"--out\", required=True)\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    memories = []\n"
        "    if state_file.exists():\n"
        "        data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "        memories = data.get(\"memories\") or []\n"
        "    pack = export_memory_pack(memories, room_id=args.room)\n"
        "    out_file = write_pack_file(Path(args.out), pack)\n"
        "    print(f\"Exported {pack['count']} memories to {out_file}\")\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/import_memory_pack.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n"
        "from ring_core.portability import merge_imported_memories\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"Merge a portable memory pack into ring_state.json\")\n"
        "    parser.add_argument(\"--pack\", required=True)\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    pack_data = json.loads(Path(args.pack).read_text(encoding=\"utf-8\"))\n"
        "    if state_file.exists():\n"
        "        state = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "    else:\n"
        "        state = {\"participants\": {}, \"projects\": {}, \"artifacts\": {}, \"messages\": [], \"memories\": []}\n"
        "    merged, added = merge_imported_memories(state.get(\"memories\") or [], pack_data)\n"
        "    state[\"memories\"] = merged\n"
        "    state_file.write_text(json.dumps(state, indent=2, ensure_ascii=False), encoding=\"utf-8\")\n"
        "    print(f\"Merged pack: added={added}, total_memories={len(merged)}\")\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/doctor.py": (
        "import json\n"
        "from pathlib import Path\n\n"
        "from ring_core.audit import persistence_health_report\n"
        "from ring_core.integrity_check import verify_artifacts_on_disk\n\n\n"
        "def main() -> None:\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    artifacts = {}\n"
        "    if state_file.exists():\n"
        "        data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "        artifacts = data.get(\"artifacts\") or {}\n"
        "    report = {\n"
        "        \"persistence\": persistence_health_report(root),\n"
        "        \"artifacts\": verify_artifacts_on_disk(artifacts),\n"
        "    }\n"
        "    print(json.dumps(report, indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "docs/MEMORY_SCHEMA.md": (
        "# Smackdown Ring Memory Schema\n\n"
        "Each entry in `memories` includes:\n"
        "- `memory_id`: Unique identifier (`mem-...`).\n"
        "- `author_id`: System or participant that committed the memory.\n"
        "- `kind`: `fact`, `decision`, `rule`, `checkpoint`, or `challenge_outcome`.\n"
        "- `summary`: Concise durable statement.\n"
        "- `room_id`, `thread_id`, `project_id`: Scope anchors.\n"
        "- `tags`, `pinned`: Retrieval and relay injection controls.\n"
        "- `supersedes_id`, `superseded_by_id`, `compacted_into_id`: Lifecycle lineage links.\n"
    ),
    "test_batch4.py": (
        "from pathlib import Path\n"
        "import tempfile\n"
        "import unittest\n\n"
        "from ring_core.memory_recall import rank_memories\n"
        "from ring_core.participant_health import summarize_participants\n"
        "from ring_core.portability import export_memory_pack, merge_imported_memories\n"
        "from ring_core.redact import redact_sensitive_tokens\n"
        "from ring_core.thread_tracker import summarize_threads\n\n\n"
        "class TestSmackdownBatch4(unittest.TestCase):\n"
        "    def test_recall_threads_portability_participants_and_redaction(self) -> None:\n"
        "        mems = [\n"
        "            {\"memory_id\": \"m-1\", \"author_id\": \"A\", \"kind\": \"rule\", \"summary\": \"Always keep journal intact\", \"room_id\": \"main-ring\", \"tags\": [\"journal\"], \"pinned\": True},\n"
        "            {\"memory_id\": \"m-2\", \"author_id\": \"B\", \"kind\": \"fact\", \"summary\": \"Journal replay tested\", \"room_id\": \"main-ring\", \"tags\": [\"journal\"], \"pinned\": False},\n"
        "        ]\n"
        "        ranked = rank_memories(mems, query=\"journal\", room_id=\"main-ring\", limit=5)\n"
        "        self.assertEqual(ranked[0][\"memory_id\"], \"m-1\")\n\n"
        "        msgs = [\n"
        "            {\"message_id\": \"msg-1\", \"author_id\": \"A\", \"room_id\": \"main-ring\", \"thread_id\": \"t-1\", \"created_at\": \"2026-12-03T00:00:00Z\"},\n"
        "            {\"message_id\": \"msg-2\", \"author_id\": \"B\", \"room_id\": \"main-ring\", \"thread_id\": \"t-1\", \"created_at\": \"2026-12-03T00:01:00Z\"},\n"
        "        ]\n"
        "        threads = summarize_threads(msgs, room_id=\"main-ring\")\n"
        "        self.assertEqual(threads[0][\"message_count\"], 2)\n\n"
        "        pack = export_memory_pack(mems, room_id=\"main-ring\")\n"
        "        merged, added = merge_imported_memories(mems, pack)\n"
        "        self.assertEqual(added, 0)\n"
        "        self.assertEqual(len(merged), 2)\n\n"
        "        parts = {\"A\": {\"platform_name\": \"AI\", \"status\": \"active\", \"connection_mode\": \"manual_relay\"}}\n"
        "        ps = summarize_participants(parts, msgs)\n"
        "        self.assertEqual(ps[0][\"messages_posted\"], 1)\n\n"
        "        redacted = redact_sensitive_tokens(\"Bearer secret_token_1234567890\")\n"
        "        self.assertIn(\"[REDACTED_TOKEN]\", redacted)\n\n\n"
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

    print(f"WROTE & COMPILED {len(created)} FILES (BATCH 4):")
    for item in created:
        print(f"  - {item}")

    proc = subprocess.run([sys.executable, "-m", "unittest", "discover", "-v"], cwd=ROOT)
    if proc.returncode != 0:
        sys.exit(proc.returncode)


if __name__ == "__main__":
    main()
