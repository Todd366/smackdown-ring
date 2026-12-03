from pathlib import Path
import py_compile
import subprocess
import sys

ROOT = Path(__file__).resolve().parent

FILES = {
    "ring_core/memory_recent_pinned_by_kind.py": (
        "def recent_pinned_by_kind(\n"
        "    memories: list[dict],\n"
        "    kind: str,\n"
        "    room_id: str | None = None,\n"
        "    limit: int = 10,\n"
        ") -> list[dict]:\n"
        "    safe_limit = max(1, int(limit))\n"
        "    wanted_kind = (kind or \"\").strip().lower()\n"
        "    if not wanted_kind:\n"
        "        return []\n"
        "    matched = [\n"
        "        dict(m) for m in memories\n"
        "        if m.get(\"pinned\")\n"
        "        and not m.get(\"superseded_by_id\")\n"
        "        and str(m.get(\"kind\") or \"\").strip().lower() == wanted_kind\n"
        "        and (room_id is None or m.get(\"room_id\") == room_id)\n"
        "    ]\n"
        "    return matched[-safe_limit:]\n"
    ),
    "ring_core/relay_payload_size.py": (
        "def measure_payload_bytes(payload: dict) -> int:\n"
        "    import json\n\n"
        "    if not isinstance(payload, dict):\n"
        "        return 0\n"
        "    return len(json.dumps(payload, ensure_ascii=False).encode(\"utf-8\"))\n"
    ),
    "ring_core/journal_corrupt_lines.py": (
        "import json\n"
        "from pathlib import Path\n\n\n"
        "def find_corrupt_journal_lines(journal_path: Path) -> list[dict]:\n"
        "    if not journal_path.exists():\n"
        "        return []\n"
        "    bad: list[dict] = []\n"
        "    for idx, line in enumerate(journal_path.read_text(encoding=\"utf-8\").splitlines(), start=1):\n"
        "        if not line.strip():\n"
        "            continue\n"
        "        try:\n"
        "            json.loads(line)\n"
        "        except json.JSONDecodeError as exc:\n"
        "            bad.append({\"line_number\": idx, \"error\": str(exc)})\n"
        "    return bad\n"
    ),
    "ring_core/room_artifact_count.py": (
        "def count_room_artifacts(artifacts: dict[str, dict], room_id: str) -> int:\n"
        "    rid = (room_id or \"\").strip()\n"
        "    if not rid:\n"
        "        return 0\n"
        "    return sum(\n"
        "        1 for rec in artifacts.values()\n"
        "        if isinstance(rec, dict) and rec.get(\"room_id\") == rid\n"
        "    )\n"
    ),
    "ring_core/prefix_stripper.py": (
        "def strip_prefix_casefold(text: str, prefix: str) -> str:\n"
        "    if not text or not prefix:\n"
        "        return text or \"\"\n"
        "    if text.lower().startswith(prefix.lower()):\n"
        "        return text[len(prefix):]\n"
        "    return text\n"
    ),
    "ops/pinned_by_kind.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.memory_recent_pinned_by_kind import recent_pinned_by_kind\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"Show recent active pinned memories for a kind\")\n"
        "    parser.add_argument(\"--kind\", required=True)\n"
        "    parser.add_argument(\"--room\", default=None)\n"
        "    parser.add_argument(\"--limit\", type=int, default=10)\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    memories = []\n"
        "    if state_file.exists():\n"
        "        data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "        memories = data.get(\"memories\") or []\n"
        "    print(json.dumps(recent_pinned_by_kind(memories, args.kind, room_id=args.room, limit=args.limit), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/corrupt_journal_lines.py": (
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.journal_corrupt_lines import find_corrupt_journal_lines\n\n\n"
        "def main() -> None:\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    print(json.dumps(find_corrupt_journal_lines(root / \"ring_journal.jsonl\"), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/room_artifact_count.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.room_artifact_count import count_room_artifacts\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"Count artifacts associated with a room\")\n"
        "    parser.add_argument(\"--room\", default=\"main-ring\")\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    artifacts = {}\n"
        "    if state_file.exists():\n"
        "        data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "        artifacts = data.get(\"artifacts\") or {}\n"
        "    print(json.dumps({\"room_id\": args.room, \"artifacts\": count_room_artifacts(artifacts, args.room)}, indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "docs/BATCH_31_SUMMARY.md": (
        "# Smackdown Ring Batch 31 Summary\n\n"
        "- Adds pinned-by-kind active memory selection, JSON payload byte measurement, corrupt journal line reporting, room artifact counting, and prefix stripping.\n"
        "- Includes CLI tools under `ops/` and unit test coverage in `test_batch31.py`.\n"
    ),
    "test_batch31.py": (
        "from pathlib import Path\n"
        "import tempfile\n"
        "import unittest\n\n\n"
        "from ring_core.journal_corrupt_lines import find_corrupt_journal_lines\n"
        "from ring_core.memory_recent_pinned_by_kind import recent_pinned_by_kind\n"
        "from ring_core.prefix_stripper import strip_prefix_casefold\n"
        "from ring_core.relay_payload_size import measure_payload_bytes\n"
        "from ring_core.room_artifact_count import count_room_artifacts\n\n\n"
        "class TestSmackdownBatch31(unittest.TestCase):\n"
        "    def test_pinned_by_kind_payload_bytes_corrupt_lines_room_arts_and_prefix(self) -> None:\n"
        "        mems = [{\"memory_id\": \"m1\", \"kind\": \"rule\", \"room_id\": \"main-ring\", \"pinned\": True}]\n"
        "        got = recent_pinned_by_kind(mems, \"rule\", room_id=\"main-ring\", limit=5)\n"
        "        self.assertEqual(len(got), 1)\n\n"
        "        self.assertGreater(measure_payload_bytes({\"content\": \"hello\"}), 5)\n\n"
        "        arts = {\"a1\": {\"room_id\": \"main-ring\"}, \"a2\": {\"room_id\": \"other\"}}\n"
        "        self.assertEqual(count_room_artifacts(arts, \"main-ring\"), 1)\n\n"
        "        self.assertEqual(strip_prefix_casefold(\"RING: Sync\", \"ring:\"), \" Sync\")\n\n"
        "        with tempfile.TemporaryDirectory() as tmp:\n"
        "            jp = Path(tmp) / \"j.jsonl\"\n"
        "            jp.write_text('{\"ok\":1}\\n{bad json\\n', encoding=\"utf-8\")\n"
        "            bad = find_corrupt_journal_lines(jp)\n"
        "            self.assertEqual(len(bad), 1)\n"
        "            self.assertEqual(bad[0][\"line_number\"], 2)\n\n\n"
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

    print(f"WROTE & COMPILED {len(created)} FILES (BATCH 31):")
    for item in created:
        print(f"  - {item}")

    proc = subprocess.run([sys.executable, "-m", "unittest", "discover", "-v"], cwd=ROOT)
    if proc.returncode != 0:
        sys.exit(proc.returncode)


if __name__ == "__main__":
    main()
