from pathlib import Path
import py_compile
import subprocess
import sys

ROOT = Path(__file__).resolve().parent

FILES = {
    "ring_core/memory_priority.py": (
        "def prioritize_memories(memories: list[dict], room_id: str | None = None) -> list[dict]:\n"
        "    active = [\n"
        "        dict(m) for m in memories\n"
        "        if not m.get(\"superseded_by_id\") and (room_id is None or m.get(\"room_id\") == room_id)\n"
        "    ]\n"
        "    kind_rank = {\"rule\": 0, \"decision\": 1, \"checkpoint\": 2, \"challenge_outcome\": 3, \"fact\": 4}\n"
        "    return sorted(\n"
        "        active,\n"
        "        key=lambda m: (\n"
        "            0 if m.get(\"pinned\") else 1,\n"
        "            kind_rank.get(str(m.get(\"kind\") or \"fact\"), 9),\n"
        "        ),\n"
        "    )\n"
    ),
    "ring_core/relay_ack.py": (
        "from ring_core.models import utc_now_iso\n\n\n"
        "def build_relay_receipt(message_id: str, target_participant_id: str, status: str = \"delivered\") -> dict:\n"
        "    return {\n"
        "        \"ring_message_id\": message_id,\n"
        "        \"target_participant_id\": target_participant_id,\n"
        "        \"status\": status,\n"
        "        \"acknowledged_at\": utc_now_iso(),\n"
        "    }\n"
    ),
    "ring_core/workspace_guard.py": (
        "from pathlib import Path\n\n\n"
        "def is_safe_workspace_path(base_dir: Path, candidate: Path) -> bool:\n"
        "    root = base_dir.resolve()\n"
        "    target = candidate.resolve()\n"
        "    try:\n"
        "        target.relative_to(root)\n"
        "        return True\n"
        "    except ValueError:\n"
        "        return False\n"
    ),
    "ring_core/checkpoint_chain.py": (
        "def extract_checkpoints(memories: list[dict], room_id: str | None = None) -> list[dict]:\n"
        "    return [\n"
        "        dict(m) for m in memories\n"
        "        if m.get(\"kind\") == \"checkpoint\"\n"
        "        and not m.get(\"superseded_by_id\")\n"
        "        and (room_id is None or m.get(\"room_id\") == room_id)\n"
        "    ]\n"
    ),
    "ring_core/diagnostics_bundle.py": (
        "from ring_core.models import utc_now_iso\n\n\n"
        "def assemble_diagnostics(health: dict, memory_stats_dict: dict, journal_summary_dict: dict) -> dict:\n"
        "    return {\n"
        "        \"generated_at\": utc_now_iso(),\n"
        "        \"health\": health,\n"
        "        \"memory_stats\": memory_stats_dict,\n"
        "        \"journal_summary\": journal_summary_dict,\n"
        "    }\n"
    ),
    "ops/priority_memories.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.memory_priority import prioritize_memories\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"Show prioritized active memories\")\n"
        "    parser.add_argument(\"--room\", default=None)\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    memories = []\n"
        "    if state_file.exists():\n"
        "        data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "        memories = data.get(\"memories\") or []\n"
        "    print(json.dumps(prioritize_memories(memories, room_id=args.room), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/checkpoint_list.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.checkpoint_chain import extract_checkpoints\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"List active checkpoint memories\")\n"
        "    parser.add_argument(\"--room\", default=None)\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    memories = []\n"
        "    if state_file.exists():\n"
        "        data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "        memories = data.get(\"memories\") or []\n"
        "    print(json.dumps(extract_checkpoints(memories, room_id=args.room), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/diag_dump.py": (
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.audit import persistence_health_report\n"
        "from ring_core.diagnostics_bundle import assemble_diagnostics\n"
        "from ring_core.journal_stats import summarize_journal_events\n"
        "from ring_core.memory_query import memory_stats\n\n\n"
        "def main() -> None:\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    memories = []\n"
        "    if state_file.exists():\n"
        "        data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "        memories = data.get(\"memories\") or []\n"
        "    bundle = assemble_diagnostics(\n"
        "        health=persistence_health_report(root),\n"
        "        memory_stats_dict=memory_stats(memories),\n"
        "        journal_summary_dict=summarize_journal_events(root / \"ring_journal.jsonl\"),\n"
        "    )\n"
        "    print(json.dumps(bundle, indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "docs/TESTING_GUIDE.md": (
        "# Smackdown Ring Testing Guide\n\n"
        "- Run all unit tests: `python -m unittest discover -v`\n"
        "- Run full compile + test verification: `bash ops/verify_ring.sh`\n"
        "- Run an isolated smoke test: `python ops/smoke_test.py`\n"
    ),
    "test_batch12.py": (
        "from pathlib import Path\n"
        "import tempfile\n"
        "import unittest\n\n\n"
        "from ring_core.checkpoint_chain import extract_checkpoints\n"
        "from ring_core.diagnostics_bundle import assemble_diagnostics\n"
        "from ring_core.memory_priority import prioritize_memories\n"
        "from ring_core.relay_ack import build_relay_receipt\n"
        "from ring_core.workspace_guard import is_safe_workspace_path\n\n\n"
        "class TestSmackdownBatch12(unittest.TestCase):\n"
        "    def test_priority_receipt_guard_checkpoints_and_diagnostics(self) -> None:\n"
        "        mems = [\n"
        "            {\"memory_id\": \"m1\", \"room_id\": \"main-ring\", \"kind\": \"fact\", \"pinned\": False, \"summary\": \"F\"},\n"
        "            {\"memory_id\": \"m2\", \"room_id\": \"main-ring\", \"kind\": \"rule\", \"pinned\": True, \"summary\": \"R\"},\n"
        "            {\"memory_id\": \"m3\", \"room_id\": \"main-ring\", \"kind\": \"checkpoint\", \"pinned\": False, \"summary\": \"CP\"},\n"
        "        ]\n"
        "        ordered = prioritize_memories(mems, room_id=\"main-ring\")\n"
        "        self.assertEqual(ordered[0][\"memory_id\"], \"m2\")\n\n"
        "        cps = extract_checkpoints(mems, room_id=\"main-ring\")\n"
        "        self.assertEqual(len(cps), 1)\n\n"
        "        rcpt = build_relay_receipt(\"msg-1\", \"SYS-B\")\n"
        "        self.assertEqual(rcpt[\"status\"], \"delivered\")\n\n"
        "        with tempfile.TemporaryDirectory() as tmp:\n"
        "            base = Path(tmp) / \"root\"\n"
        "            inside = base / \"sub\"\n"
        "            outside = Path(tmp) / \"outside\"\n"
        "            inside.mkdir(parents=True)\n"
        "            outside.mkdir()\n"
        "            self.assertTrue(is_safe_workspace_path(base, inside))\n"
        "            self.assertFalse(is_safe_workspace_path(base, outside))\n\n"
        "        diag = assemble_diagnostics({\"ok\": True}, {\"total\": 3}, {\"valid_events\": 1})\n"
        "        self.assertEqual(diag[\"memory_stats\"][\"total\"], 3)\n\n\n"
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

    print(f"WROTE & COMPILED {len(created)} FILES (BATCH 12):")
    for item in created:
        print(f"  - {item}")

    proc = subprocess.run([sys.executable, "-m", "unittest", "discover", "-v"], cwd=ROOT)
    if proc.returncode != 0:
        sys.exit(proc.returncode)


if __name__ == "__main__":
    main()
