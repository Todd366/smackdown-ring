from pathlib import Path
import py_compile
import subprocess
import sys

ROOT = Path(__file__).resolve().parent

FILES = {
    "ring_core/memory_kind_filter.py": (
        "def filter_by_kinds(memories: list[dict], kinds: list[str], room_id: str | None = None) -> list[dict]:\n"
        "    wanted = {str(k).strip().lower() for k in kinds if str(k).strip()}\n"
        "    if not wanted:\n"
        "        return []\n"
        "    out: list[dict] = []\n"
        "    for m in memories:\n"
        "        if m.get(\"superseded_by_id\"):\n"
        "            continue\n"
        "        if room_id and m.get(\"room_id\") != room_id:\n"
        "            continue\n"
        "        if str(m.get(\"kind\") or \"\").strip().lower() in wanted:\n"
        "            out.append(dict(m))\n"
        "    return out\n"
    ),
    "ring_core/handoff_markdown.py": (
        "def render_handoff_markdown(pack: dict) -> str:\n"
        "    if isinstance(pack.get(\"handoff_markdown\"), str) and pack[\"handoff_markdown\"].strip():\n"
        "        return pack[\"handoff_markdown\"]\n"
        "    room = pack.get(\"room_id\", \"main-ring\")\n"
        "    target = pack.get(\"target_system\", \"NEXT-SYS\")\n"
        "    return f\"# Handoff to {target} ({room})\\n\\nNo detailed briefing text was supplied.\"\n"
    ),
    "ring_core/journal_replay_check.py": (
        "import json\n"
        "from pathlib import Path\n\n\n"
        "def inspect_journal_replay_readiness(journal_path: Path) -> dict:\n"
        "    if not journal_path.exists():\n"
        "        return {\"exists\": False, \"parseable_lines\": 0, \"corrupt_lines\": 0, \"ready\": False}\n"
        "    ok_lines = 0\n"
        "    bad_lines = 0\n"
        "    for line in journal_path.read_text(encoding=\"utf-8\").splitlines():\n"
        "        if not line.strip():\n"
        "            continue\n"
        "        try:\n"
        "            json.loads(line)\n"
        "            ok_lines += 1\n"
        "        except json.JSONDecodeError:\n"
        "            bad_lines += 1\n"
        "    return {\n"
        "        \"exists\": True,\n"
        "        \"parseable_lines\": ok_lines,\n"
        "        \"corrupt_lines\": bad_lines,\n"
        "        \"ready\": (bad_lines == 0),\n"
        "    }\n"
    ),
    "ring_core/artifact_stats_by_ext.py": (
        "from collections import Counter\n\n\n"
        "def artifact_extensions_summary(artifacts: dict[str, dict]) -> dict[str, int]:\n"
        "    counts: Counter[str] = Counter()\n"
        "    for _, rec in artifacts.items():\n"
        "        fname = str(rec.get(\"filename\") or \"\")\n"
        "        ext = fname.rsplit(\".\", 1)[-1].lower() if \".\" in fname else \"none\"\n"
        "        counts[ext] += 1\n"
        "    return dict(counts)\n"
    ),
    "ring_core/path_normalizer.py": (
        "from pathlib import Path\n\n\n"
        "def normalize_rel_path(rel_path: str) -> str:\n"
        "    p = Path(rel_path.replace(\"\\\\\", \"/\"))\n"
        "    parts = [part for part in p.parts if part not in (\"\", \".\")]\n"
        "    return \"/\".join(parts)\n"
    ),
    "ops/kinds_select.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.memory_kind_filter import filter_by_kinds\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"Filter active memories by one or more kinds\")\n"
        "    parser.add_argument(\"--kinds\", nargs=\"+\", default=[\"rule\", \"decision\"])\n"
        "    parser.add_argument(\"--room\", default=None)\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    memories = []\n"
        "    if state_file.exists():\n"
        "        data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "        memories = data.get(\"memories\") or []\n"
        "    print(json.dumps(filter_by_kinds(memories, args.kinds, room_id=args.room), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/replay_check.py": (
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.journal_replay_check import inspect_journal_replay_readiness\n\n\n"
        "def main() -> None:\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    print(json.dumps(inspect_journal_replay_readiness(root / \"ring_journal.jsonl\"), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/artifact_exts.py": (
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.artifact_stats_by_ext import artifact_extensions_summary\n\n\n"
        "def main() -> None:\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    artifacts = {}\n"
        "    if state_file.exists():\n"
        "        data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "        artifacts = data.get(\"artifacts\") or {}\n"
        "    print(json.dumps(artifact_extensions_summary(artifacts), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "docs/SECURITY_HARDENING.md": (
        "# Smackdown Ring Security Hardening\n\n"
        "- File path operations resolve targets inside confined directories to block traversal.\n"
        "- Request payloads enforce explicit size limits and return structured JSON errors with `X-Request-ID`.\n"
        "- External relay payloads are tagged as untrusted input so downstream agents treat them as data.\n"
    ),
    "test_batch18.py": (
        "from pathlib import Path\n"
        "import tempfile\n"
        "import unittest\n\n\n"
        "from ring_core.artifact_stats_by_ext import artifact_extensions_summary\n"
        "from ring_core.handoff_markdown import render_handoff_markdown\n"
        "from ring_core.journal_replay_check import inspect_journal_replay_readiness\n"
        "from ring_core.memory_kind_filter import filter_by_kinds\n"
        "from ring_core.path_normalizer import normalize_rel_path\n\n\n"
        "class TestSmackdownBatch18(unittest.TestCase):\n"
        "    def test_kinds_handoff_md_replay_check_exts_and_path_norm(self) -> None:\n"
        "        mems = [{\"memory_id\": \"m1\", \"kind\": \"rule\", \"room_id\": \"main-ring\"}]\n"
        "        self.assertEqual(len(filter_by_kinds(mems, [\"rule\"])), 1)\n\n"
        "        md = render_handoff_markdown({\"handoff_markdown\": \"# Custom\"})\n"
        "        self.assertEqual(md, \"# Custom\")\n\n"
        "        exts = artifact_extensions_summary({\"a1\": {\"filename\": \"notes.md\"}, \"a2\": {\"filename\": \"dump.json\"}})\n"
        "        self.assertEqual(exts[\"md\"], 1)\n\n"
        "        self.assertEqual(normalize_rel_path(\"./ring_core//store.py\"), \"ring_core/store.py\")\n\n"
        "        with tempfile.TemporaryDirectory() as tmp:\n"
        "            jp = Path(tmp) / \"j.jsonl\"\n"
        "            jp.write_text('{\"ok\":true}\\n', encoding=\"utf-8\")\n"
        "            info = inspect_journal_replay_readiness(jp)\n"
        "            self.assertTrue(info[\"ready\"])\n\n\n"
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

    print(f"WROTE & COMPILED {len(created)} FILES (BATCH 18):")
    for item in created:
        print(f"  - {item}")

    proc = subprocess.run([sys.executable, "-m", "unittest", "discover", "-v"], cwd=ROOT)
    if proc.returncode != 0:
        sys.exit(proc.returncode)


if __name__ == "__main__":
    main()
