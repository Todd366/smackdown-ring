from pathlib import Path
import py_compile
import subprocess
import sys

ROOT = Path(__file__).resolve().parent

FILES = {
    "ring_core/memory_recent_outcomes.py": (
        "def recent_challenge_outcomes(memories: list[dict], room_id: str | None = None, limit: int = 10) -> list[dict]:\n"
        "    safe_limit = max(1, int(limit))\n"
        "    matched = [\n"
        "        dict(m) for m in memories\n"
        "        if m.get(\"kind\") == \"challenge_outcome\"\n"
        "        and not m.get(\"superseded_by_id\")\n"
        "        and (room_id is None or m.get(\"room_id\") == room_id)\n"
        "    ]\n"
        "    return matched[-safe_limit:]\n"
    ),
    "ring_core/relay_delivery_stats.py": (
        "def summarize_delivery_results(results: list[dict]) -> dict:\n"
        "    total = len(results)\n"
        "    ok = sum(1 for r in results if r.get(\"ok\") or r.get(\"status\") in (\"ok\", \"delivered\", \"sent\"))\n"
        "    failed = total - ok\n"
        "    return {\"total\": total, \"succeeded\": ok, \"failed\": failed}\n"
    ),
    "ring_core/state_empty_check.py": (
        "def is_state_empty(state: dict) -> bool:\n"
        "    if not isinstance(state, dict) or not state:\n"
        "        return True\n"
        "    has_dicts = any(bool(state.get(k)) for k in (\"participants\", \"projects\", \"artifacts\"))\n"
        "    has_lists = any(bool(state.get(k)) for k in (\"messages\", \"memories\"))\n"
        "    return not (has_dicts or has_lists)\n"
    ),
    "ring_core/room_participant_list.py": (
        "def list_room_authors(messages: list[dict], memories: list[dict], room_id: str) -> list[str]:\n"
        "    seen: list[str] = []\n"
        "    for src in (messages, memories):\n"
        "        for item in src:\n"
        "            if item.get(\"room_id\") != room_id:\n"
        "                continue\n"
        "            aid = item.get(\"author_id\")\n"
        "            if isinstance(aid, str) and aid.strip() and aid.strip() not in seen:\n"
        "                seen.append(aid.strip())\n"
        "    return seen\n"
    ),
    "ring_core/env_int_parser.py": (
        "def parse_int_env(raw: str | None, default: int, min_val: int | None = None) -> int:\n"
        "    if raw is None or not str(raw).strip():\n"
        "        val = int(default)\n"
        "    else:\n"
        "        try:\n"
        "            val = int(str(raw).strip())\n"
        "        except ValueError:\n"
        "            val = int(default)\n"
        "    if min_val is not None and val < min_val:\n"
        "        return int(min_val)\n"
        "    return val\n"
    ),
    "ops/outcomes_recent.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.memory_recent_outcomes import recent_challenge_outcomes\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"Show recent active challenge_outcome memories\")\n"
        "    parser.add_argument(\"--room\", default=None)\n"
        "    parser.add_argument(\"--limit\", type=int, default=10)\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    memories = []\n"
        "    if state_file.exists():\n"
        "        data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "        memories = data.get(\"memories\") or []\n"
        "    print(json.dumps(recent_challenge_outcomes(memories, room_id=args.room, limit=args.limit), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/room_authors.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.room_participant_list import list_room_authors\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"List distinct authors seen in a room\")\n"
        "    parser.add_argument(\"--room\", default=\"main-ring\")\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    data = json.loads(state_file.read_text(encoding=\"utf-8\")) if state_file.exists() else {}\n"
        "    authors = list_room_authors(data.get(\"messages\") or [], data.get(\"memories\") or [], args.room)\n"
        "    print(json.dumps(authors, indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/state_empty.py": (
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.state_empty_check import is_state_empty\n\n\n"
        "def main() -> None:\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    data = json.loads(state_file.read_text(encoding=\"utf-8\")) if state_file.exists() else {}\n"
        "    print(json.dumps({\"empty\": is_state_empty(data)}, indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "docs/ROADMAP.md": (
        "# Smackdown Ring Roadmap\n\n"
        "- **Phase 1 (Complete)**: Core `RingStore` journal + atomic snapshot persistence, backups, memory vault, and multi-batch test suite.\n"
        "- **Phase 2 (In Progress)**: Direct integration of modular memory recall, handoff, and diagnostics helpers into `app.py` and `relay_cli.py`.\n"
        "- **Phase 3 (Planned)**: Automated end-to-end relay drills and multi-agent session playbooks.\n"
    ),
    "test_batch25.py": (
        "import unittest\n\n\n"
        "from ring_core.env_int_parser import parse_int_env\n"
        "from ring_core.memory_recent_outcomes import recent_challenge_outcomes\n"
        "from ring_core.relay_delivery_stats import summarize_delivery_results\n"
        "from ring_core.room_participant_list import list_room_authors\n"
        "from ring_core.state_empty_check import is_state_empty\n\n\n"
        "class TestSmackdownBatch25(unittest.TestCase):\n"
        "    def test_outcomes_delivery_stats_empty_check_room_authors_and_int_env(self) -> None:\n"
        "        mems = [{\"memory_id\": \"m1\", \"kind\": \"challenge_outcome\", \"room_id\": \"main-ring\", \"author_id\": \"SYS-A\"}]\n"
        "        outs = recent_challenge_outcomes(mems, room_id=\"main-ring\", limit=5)\n"
        "        self.assertEqual(len(outs), 1)\n\n"
        "        stats = summarize_delivery_results([{\"ok\": True}, {\"ok\": False}])\n"
        "        self.assertEqual(stats[\"succeeded\"], 1)\n"
        "        self.assertEqual(stats[\"failed\"], 1)\n\n"
        "        self.assertFalse(is_state_empty({\"memories\": mems}))\n"
        "        self.assertTrue(is_state_empty({}))\n\n"
        "        authors = list_room_authors([], mems, \"main-ring\")\n"
        "        self.assertEqual(authors, [\"SYS-A\"])\n\n"
        "        self.assertEqual(parse_int_env(\"25\", 10), 25)\n"
        "        self.assertEqual(parse_int_env(\"bad\", 10), 10)\n\n\n"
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

    print(f"WROTE & COMPILED {len(created)} FILES (BATCH 25):")
    for item in created:
        print(f"  - {item}")

    proc = subprocess.run([sys.executable, "-m", "unittest", "discover", "-v"], cwd=ROOT)
    if proc.returncode != 0:
        sys.exit(proc.returncode)


if __name__ == "__main__":
    main()
