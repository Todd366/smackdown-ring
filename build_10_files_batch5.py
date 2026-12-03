from pathlib import Path
import py_compile
import subprocess
import sys

ROOT = Path(__file__).resolve().parent

FILES = {
    "ring_core/memory_timeline.py": (
        "from typing import Optional\n\n\n"
        "def timeline_entries(\n"
        "    memories: list[dict],\n"
        "    room_id: Optional[str] = None,\n"
        "    since_iso: Optional[str] = None,\n"
        "    limit: int = 100,\n"
        ") -> list[dict]:\n"
        "    out: list[dict] = []\n"
        "    for m in memories:\n"
        "        if room_id and m.get(\"room_id\") != room_id:\n"
        "            continue\n"
        "        created = str(m.get(\"created_at\") or \"\")\n"
        "        if since_iso and created and created < since_iso:\n"
        "            continue\n"
        "        out.append(dict(m))\n"
        "    return out[-max(1, int(limit)) :]\n"
    ),
    "ring_core/checkpoint_builder.py": (
        "from typing import Optional\n\n\n"
        "def compose_checkpoint_summary(\n"
        "    room_id: str,\n"
        "    memories: list[dict],\n"
        "    thread_id: Optional[str] = None,\n"
        "    max_items: int = 12,\n"
        ") -> str:\n"
        "    scoped = [\n"
        "        m for m in memories\n"
        "        if m.get(\"room_id\") == room_id\n"
        "        and (thread_id is None or m.get(\"thread_id\") == thread_id)\n"
        "        and not m.get(\"superseded_by_id\")\n"
        "    ]\n"
        "    pinned = [m for m in scoped if m.get(\"pinned\")][-max_items:]\n"
        "    recent = [m for m in scoped if not m.get(\"pinned\")][-max_items:]\n"
        "    lines = [f\"Checkpoint [{room_id}\" + (f\"/{thread_id}\" if thread_id else \"\") + \"]\"]\n"
        "    if pinned:\n"
        "        lines.append(\"Pinned: \" + \"; \".join(str(x.get(\"summary\", \"\")) for x in pinned))\n"
        "    if recent:\n"
        "        lines.append(\"Recent: \" + \"; \".join(str(x.get(\"summary\", \"\")) for x in recent))\n"
        "    return \" | \".join(lines)[:3900]\n"
    ),
    "ring_core/relay_batch.py": (
        "from ring_core.models import utc_now_iso\n\n\n"
        "def build_multi_target_relay_bundle(\n"
        "    message_id: str,\n"
        "    room_id: str,\n"
        "    payload_text: str,\n"
        "    targets: list[str],\n"
        "    included_memories: list[dict],\n"
        "    attached_artifacts: list[dict],\n"
        ") -> dict:\n"
        "    clean_targets = [t.strip() for t in targets if isinstance(t, str) and t.strip()]\n"
        "    packets = [\n"
        "        {\n"
        "            \"target_participant_id\": tgt,\n"
        "            \"ring_message_id\": message_id,\n"
        "            \"room_id\": room_id,\n"
        "            \"payload_text\": payload_text,\n"
        "            \"included_memories\": list(included_memories),\n"
        "            \"attached_artifacts\": list(attached_artifacts),\n"
        "            \"untrusted_external_content\": True,\n"
        "        }\n"
        "        for tgt in clean_targets\n"
        "    ]\n"
        "    return {\n"
        "        \"ring_message_id\": message_id,\n"
        "        \"room_id\": room_id,\n"
        "        \"target_count\": len(packets),\n"
        "        \"generated_at\": utc_now_iso(),\n"
        "        \"packets\": packets,\n"
        "    }\n"
    ),
    "ring_core/journal_stats.py": (
        "from collections import Counter\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "def summarize_journal_events(journal_path: Path) -> dict:\n"
        "    if not journal_path.exists():\n"
        "        return {\"exists\": False, \"total_lines\": 0, \"valid_events\": 0, \"by_type\": {}}\n"
        "    counts: Counter[str] = Counter()\n"
        "    total_lines = 0\n"
        "    valid = 0\n"
        "    for line in journal_path.read_text(encoding=\"utf-8\").splitlines():\n"
        "        if not line.strip():\n"
        "            continue\n"
        "        total_lines += 1\n"
        "        try:\n"
        "            obj = json.loads(line)\n"
        "        except json.JSONDecodeError:\n"
        "            continue\n"
        "        if isinstance(obj, dict) and obj.get(\"event_type\"):\n"
        "            valid += 1\n"
        "            counts[str(obj[\"event_type\"])] += 1\n"
        "    return {\n"
        "        \"exists\": True,\n"
        "        \"total_lines\": total_lines,\n"
        "        \"valid_events\": valid,\n"
        "        \"by_type\": dict(counts),\n"
        "    }\n"
    ),
    "ring_core/schema_check.py": (
        "REQUIRED_STATE_KEYS = (\"participants\", \"projects\", \"artifacts\", \"messages\", \"memories\")\n\n\n"
        "def validate_state_envelope(data: object) -> tuple[bool, list[str]]:\n"
        "    if not isinstance(data, dict):\n"
        "        return False, [\"state root must be a JSON object\"]\n"
        "    missing = [k for k in REQUIRED_STATE_KEYS if k not in data]\n"
        "    errors = [f\"missing key: {k}\" for k in missing]\n"
        "    if \"messages\" in data and not isinstance(data[\"messages\"], list):\n"
        "        errors.append(\"messages must be a list\")\n"
        "    if \"memories\" in data and not isinstance(data[\"memories\"], list):\n"
        "        errors.append(\"memories must be a list\")\n"
        "    for dict_key in (\"participants\", \"projects\", \"artifacts\"):\n"
        "        if dict_key in data and not isinstance(data[dict_key], dict):\n"
        "            errors.append(f\"{dict_key} must be a dict\")\n"
        "    return (len(errors) == 0), errors\n"
    ),
    "ops/journal_summary.py": (
        "import json\n"
        "from pathlib import Path\n\n"
        "from ring_core.journal_stats import summarize_journal_events\n\n\n"
        "def main() -> None:\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    print(json.dumps(summarize_journal_events(root / \"ring_journal.jsonl\"), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/validate_state.py": (
        "import json\n"
        "from pathlib import Path\n"
        "import sys\n\n"
        "from ring_core.schema_check import validate_state_envelope\n\n\n"
        "def main() -> None:\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    if not state_file.exists():\n"
        "        print(json.dumps({\"valid\": False, \"reason\": \"ring_state.json missing\"}, indent=2))\n"
        "        sys.exit(1)\n"
        "    data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "    ok, errors = validate_state_envelope(data)\n"
        "    print(json.dumps({\"valid\": ok, \"errors\": errors}, indent=2))\n"
        "    if not ok:\n"
        "        sys.exit(1)\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/build_handoff.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n"
        "from ring_core.handoff import build_handoff_pack\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"Build a multi-system handoff briefing\")\n"
        "    parser.add_argument(\"--room\", default=\"main-ring\")\n"
        "    parser.add_argument(\"--target\", default=\"SYS-NEXT\")\n"
        "    parser.add_argument(\"--out\", default=None)\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    data = json.loads(state_file.read_text(encoding=\"utf-8\")) if state_file.exists() else {}\n"
        "    pack = build_handoff_pack(\n"
        "        room_id=args.room,\n"
        "        target_system=args.target,\n"
        "        memories=data.get(\"memories\") or [],\n"
        "        messages=data.get(\"messages\") or [],\n"
        "        artifacts=list((data.get(\"artifacts\") or {}).values()),\n"
        "    )\n"
        "    if args.out:\n"
        "        out_p = Path(args.out)\n"
        "        out_p.parent.mkdir(parents=True, exist_ok=True)\n"
        "        out_p.write_text(pack[\"handoff_markdown\"], encoding=\"utf-8\")\n"
        "        print(f\"Wrote handoff briefing to {out_p}\")\n"
        "    else:\n"
        "        print(pack[\"handoff_markdown\"])\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "docs/RELAY_WORKFLOW.md": (
        "# Smackdown Ring Relay & Handoff Workflow\n\n"
        "1. Register systems and approve via `/join` or `POST /participants/register` + `POST /participants/{id}/approve`.\n"
        "2. Commit durable memories via `POST /memory` or `relay_cli.py remember --pin`.\n"
        "3. Post ring messages via `POST /ring/messages` and build relay packets via `GET /relay/{msg_id}/target/{target_id}`.\n"
        "4. Generate session handoff briefings with `ops/build_handoff.py` or `GET /memory/bootstrap`.\n"
    ),
    "test_batch5.py": (
        "from pathlib import Path\n"
        "import tempfile\n"
        "import unittest\n\n"
        "from ring_core.checkpoint_builder import compose_checkpoint_summary\n"
        "from ring_core.journal_stats import summarize_journal_events\n"
        "from ring_core.memory_timeline import timeline_entries\n"
        "from ring_core.relay_batch import build_multi_target_relay_bundle\n"
        "from ring_core.schema_check import validate_state_envelope\n\n\n"
        "class TestSmackdownBatch5(unittest.TestCase):\n"
        "    def test_timeline_checkpoint_relay_batch_journal_and_schema(self) -> None:\n"
        "        mems = [\n"
        "            {\"memory_id\": \"m1\", \"room_id\": \"main-ring\", \"summary\": \"Rule A\", \"pinned\": True, \"created_at\": \"2026-12-01T00:00:00Z\"},\n"
        "            {\"memory_id\": \"m2\", \"room_id\": \"main-ring\", \"summary\": \"Fact B\", \"pinned\": False, \"created_at\": \"2026-12-03T00:00:00Z\"},\n"
        "        ]\n"
        "        tl = timeline_entries(mems, room_id=\"main-ring\", since_iso=\"2026-12-02T00:00:00Z\")\n"
        "        self.assertEqual(len(tl), 1)\n\n"
        "        cp = compose_checkpoint_summary(\"main-ring\", mems)\n"
        "        self.assertIn(\"Rule A\", cp)\n\n"
        "        bundle = build_multi_target_relay_bundle(\"msg-1\", \"main-ring\", \"hello\", [\"SYS-A\", \"SYS-B\"], mems, [])\n"
        "        self.assertEqual(bundle[\"target_count\"], 2)\n\n"
        "        ok, errs = validate_state_envelope({\"participants\": {}, \"projects\": {}, \"artifacts\": {}, \"messages\": [], \"memories\": []})\n"
        "        self.assertTrue(ok)\n"
        "        self.assertEqual(errs, [])\n\n"
        "        with tempfile.TemporaryDirectory() as tmp:\n"
        "            jp = Path(tmp) / \"ring_journal.jsonl\"\n"
        "            jp.write_text('{\"event_type\":\"memory_committed\"}\\n', encoding=\"utf-8\")\n"
        "            js = summarize_journal_events(jp)\n"
        "            self.assertEqual(js[\"valid_events\"], 1)\n\n\n"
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

    print(f"WROTE & COMPILED {len(created)} FILES (BATCH 5):")
    for item in created:
        print(f"  - {item}")

    proc = subprocess.run([sys.executable, "-m", "unittest", "discover", "-v"], cwd=ROOT)
    if proc.returncode != 0:
        sys.exit(proc.returncode)


if __name__ == "__main__":
    main()
