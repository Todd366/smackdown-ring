from pathlib import Path
import py_compile
import subprocess
import sys

ROOT = Path(__file__).resolve().parent

FILES = {
    "ring_core/memory_excerpts.py": (
        "def format_memory_bullets(memories: list[dict], max_items: int = 20) -> list[str]:\n"
        "    safe_max = max(1, int(max_items))\n"
        "    out: list[str] = []\n"
        "    for m in memories[:safe_max]:\n"
        "        mid = m.get(\"memory_id\") or \"mem-?\"\n"
        "        kind = m.get(\"kind\") or \"fact\"\n"
        "        summary = str(m.get(\"summary\") or \"\").strip()\n"
        "        pin = \" [PIN]\" if m.get(\"pinned\") else \"\"\n"
        "        out.append(f\"- [{kind}]{pin} ({mid}): {summary}\")\n"
        "    return out\n"
    ),
    "ring_core/session_resume.py": (
        "from ring_core.models import utc_now_iso\n\n\n"
        "def build_resume_packet(room_id: str, session_label: str, active_memories: list[dict], recent_messages: list[dict]) -> dict:\n"
        "    pinned = [m for m in active_memories if m.get(\"pinned\")]\n"
        "    return {\n"
        "        \"room_id\": room_id,\n"
        "        \"session_label\": session_label,\n"
        "        \"resumed_at\": utc_now_iso(),\n"
        "        \"pinned_memories\": pinned,\n"
        "        \"recent_messages\": recent_messages[-10:],\n"
        "    }\n"
    ),
    "ring_core/state_diff.py": (
        "def summarize_state_delta(old_state: dict, new_state: dict) -> dict:\n"
        "    keys = (\"participants\", \"projects\", \"artifacts\", \"messages\", \"memories\")\n"
        "    delta: dict[str, int] = {}\n"
        "    for k in keys:\n"
        "        old_val = old_state.get(k) or ([] if k in (\"messages\", \"memories\") else {})\n"
        "        new_val = new_state.get(k) or ([] if k in (\"messages\", \"memories\") else {})\n"
        "        delta[k] = len(new_val) - len(old_val)\n"
        "    return delta\n"
    ),
    "ring_core/artifact_lookup.py": (
        "def find_artifacts_by_filename(artifacts: dict[str, dict], filename_substr: str) -> list[dict]:\n"
        "    needle = (filename_substr or \"\").strip().lower()\n"
        "    if not needle:\n"
        "        return []\n"
        "    matches: list[dict] = []\n"
        "    for aid, rec in sorted(artifacts.items()):\n"
        "        fname = str(rec.get(\"filename\") or \"\").lower()\n"
        "        if needle in fname:\n"
        "            item = dict(rec)\n"
        "            item.setdefault(\"artifact_id\", aid)\n"
        "            matches.append(item)\n"
        "    return matches\n"
    ),
    "ring_core/time_window.py": (
        "def within_iso_window(ts: str | None, start_iso: str | None = None, end_iso: str | None = None) -> bool:\n"
        "    if not ts:\n"
        "        return start_iso is None and end_iso is None\n"
        "    if start_iso and ts < start_iso:\n"
        "        return False\n"
        "    if end_iso and ts > end_iso:\n"
        "        return False\n"
        "    return True\n"
    ),
    "ops/resume_session.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.session_resume import build_resume_packet\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"Build a session resume packet for a room\")\n"
        "    parser.add_argument(\"--room\", default=\"main-ring\")\n"
        "    parser.add_argument(\"--label\", default=\"session-resume\")\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    data = json.loads(state_file.read_text(encoding=\"utf-8\")) if state_file.exists() else {}\n"
        "    active = [m for m in (data.get(\"memories\") or []) if not m.get(\"superseded_by_id\") and m.get(\"room_id\") == args.room]\n"
        "    msgs = [m for m in (data.get(\"messages\") or []) if m.get(\"room_id\") == args.room]\n"
        "    print(json.dumps(build_resume_packet(args.room, args.label, active, msgs), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/find_artifacts.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.artifact_lookup import find_artifacts_by_filename\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"Search stored artifacts by filename substring\")\n"
        "    parser.add_argument(\"--query\", required=True)\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    artifacts = {}\n"
        "    if state_file.exists():\n"
        "        data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "        artifacts = data.get(\"artifacts\") or {}\n"
        "    print(json.dumps(find_artifacts_by_filename(artifacts, args.query), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/full_check.py": (
        "import json\n"
        "from pathlib import Path\n"
        "import subprocess\n"
        "import sys\n\n\n"
        "def main() -> None:\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    proc = subprocess.run([sys.executable, \"-m\", \"unittest\", \"discover\", \"-v\"], cwd=root)\n"
        "    print(json.dumps({\"unittest_passed\": proc.returncode == 0, \"returncode\": proc.returncode}))\n"
        "    if proc.returncode != 0:\n"
        "        sys.exit(proc.returncode)\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "docs/HANDOFF_PROTOCOL.md": (
        "# Smackdown Ring Session Handoff Protocol\n\n"
        "- Pin non-negotiable rules, architecture choices, and active milestones before switching AI sessions.\n"
        "- Generate a handoff pack via `ops/build_handoff.py` or a resume packet via `ops/resume_session.py`.\n"
        "- Verify journal and state health via `ops/verify_ring.sh` after handoffs or recoveries.\n"
    ),
    "test_batch14.py": (
        "import unittest\n\n\n"
        "from ring_core.artifact_lookup import find_artifacts_by_filename\n"
        "from ring_core.memory_excerpts import format_memory_bullets\n"
        "from ring_core.session_resume import build_resume_packet\n"
        "from ring_core.state_diff import summarize_state_delta\n"
        "from ring_core.time_window import within_iso_window\n\n\n"
        "class TestSmackdownBatch14(unittest.TestCase):\n"
        "    def test_bullets_resume_delta_artifacts_and_time_window(self) -> None:\n"
        "        mems = [{\"memory_id\": \"m1\", \"kind\": \"rule\", \"summary\": \"Keep state\", \"pinned\": True}]\n"
        "        bullets = format_memory_bullets(mems)\n"
        "        self.assertIn(\"[PIN]\", bullets[0])\n\n"
        "        pkt = build_resume_packet(\"main-ring\", \"s1\", mems, [])\n"
        "        self.assertEqual(pkt[\"room_id\"], \"main-ring\")\n\n"
        "        delta = summarize_state_delta({\"memories\": mems}, {\"memories\": mems + [{\"memory_id\": \"m2\"}]})\n"
        "        self.assertEqual(delta[\"memories\"], 1)\n\n"
        "        arts = {\"a1\": {\"filename\": \"ring_bundle.zip\", \"size_bytes\": 10}}\n"
        "        self.assertEqual(len(find_artifacts_by_filename(arts, \"bundle\")), 1)\n\n"
        "        self.assertTrue(within_iso_window(\"2026-12-03T12:00:00Z\", start_iso=\"2026-12-03T00:00:00Z\"))\n"
        "        self.assertFalse(within_iso_window(\"2026-12-01T12:00:00Z\", start_iso=\"2026-12-03T00:00:00Z\"))\n\n\n"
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

    print(f"WROTE & COMPILED {len(created)} FILES (BATCH 14):")
    for item in created:
        print(f"  - {item}")

    proc = subprocess.run([sys.executable, "-m", "unittest", "discover", "-v"], cwd=ROOT)
    if proc.returncode != 0:
        sys.exit(proc.returncode)


if __name__ == "__main__":
    main()
