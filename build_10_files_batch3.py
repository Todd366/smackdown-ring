import json
from pathlib import Path
import py_compile
import subprocess
import sys

ROOT = Path(__file__).resolve().parent

FILES = {
    "ring_core/memory_index.py": (
        "from collections import defaultdict\n\n\n"
        "def index_memories_by_tag(memories: list[dict]) -> dict[str, list[str]]:\n"
        "    idx: dict[str, list[str]] = defaultdict(list)\n"
        "    for m in memories:\n"
        "        if m.get(\"superseded_by_id\"):\n"
        "            continue\n"
        "        mid = m.get(\"memory_id\")\n"
        "        if not mid:\n"
        "            continue\n"
        "        for tag in (m.get(\"tags\") or []):\n"
        "            t = str(tag).strip().lower()\n"
        "            if t:\n"
        "                idx[t].append(mid)\n"
        "    return dict(idx)\n\n\n"
        "def find_by_tags(memories: list[dict], tags: list[str], match_all: bool = False) -> list[dict]:\n"
        "    wanted = [str(t).strip().lower() for t in tags if str(t).strip()]\n"
        "    if not wanted:\n"
        "        return []\n"
        "    wanted_set = set(wanted)\n"
        "    out: list[dict] = []\n"
        "    for m in memories:\n"
        "        if m.get(\"superseded_by_id\"):\n"
        "            continue\n"
        "        present = {str(t).strip().lower() for t in (m.get(\"tags\") or [])}\n"
        "        matched = (wanted_set.issubset(present)) if match_all else bool(wanted_set & present)\n"
        "        if matched:\n"
        "            out.append(dict(m))\n"
        "    return out\n"
    ),
    "ring_core/room_digest.py": (
        "from ring_core.models import utc_now_iso\n\n\n"
        "def build_room_digest(room_id: str, messages: list[dict], memories: list[dict], projects: list[dict]) -> dict:\n"
        "    rm = [m for m in messages if m.get(\"room_id\") == room_id]\n"
        "    r_mem = [x for x in memories if x.get(\"room_id\") == room_id and not x.get(\"superseded_by_id\")]\n"
        "    r_proj = [p for p in projects if p.get(\"room_id\") == room_id]\n"
        "    authors = sorted({str(m.get(\"author_id\", \"\")) for m in rm if m.get(\"author_id\")})\n"
        "    pinned = [x for x in r_mem if x.get(\"pinned\")]\n"
        "    return {\n"
        "        \"room_id\": room_id,\n"
        "        \"generated_at\": utc_now_iso(),\n"
        "        \"message_count\": len(rm),\n"
        "        \"active_memory_count\": len(r_mem),\n"
        "        \"pinned_memory_count\": len(pinned),\n"
        "        \"project_count\": len(r_proj),\n"
        "        \"participants_seen\": authors,\n"
        "        \"latest_message_id\": rm[-1].get(\"message_id\") if rm else None,\n"
        "    }\n"
    ),
    "ring_core/conflict_detector.py": (
        "def detect_duplicate_summaries(memories: list[dict]) -> list[dict]:\n"
        "    seen: dict[str, str] = {}\n"
        "    dupes: list[dict] = []\n"
        "    for m in memories:\n"
        "        if m.get(\"superseded_by_id\"):\n"
        "            continue\n"
        "        key = \" \".join(str(m.get(\"summary\", \"\")).lower().split())\n"
        "        mid = str(m.get(\"memory_id\", \"\"))\n"
        "        if not key or not mid:\n"
        "            continue\n"
        "        if key in seen:\n"
        "            dupes.append({\"memory_id\": mid, \"duplicate_of\": seen[key], \"summary\": m.get(\"summary\")})\n"
        "        else:\n"
        "            seen[key] = mid\n"
        "    return dupes\n"
    ),
    "ring_core/integrity_check.py": (
        "import hashlib\n"
        "from pathlib import Path\n\n\n"
        "def verify_artifacts_on_disk(artifacts: dict[str, dict]) -> dict:\n"
        "    checked = 0\n"
        "    missing = []\n"
        "    mismatched = []\n"
        "    for aid, art in artifacts.items():\n"
        "        checked += 1\n"
        "        raw_path = art.get(\"stored_path\")\n"
        "        if not raw_path:\n"
        "            missing.append(aid)\n"
        "            continue\n"
        "        fp = Path(raw_path)\n"
        "        if not fp.is_file():\n"
        "            missing.append(aid)\n"
        "            continue\n"
        "        expected = art.get(\"sha256\")\n"
        "        if expected:\n"
        "            actual = hashlib.sha256(fp.read_bytes()).hexdigest()\n"
        "            if actual != expected:\n"
        "                mismatched.append(aid)\n"
        "    return {\n"
        "        \"checked\": checked,\n"
        "        \"missing_count\": len(missing),\n"
        "        \"mismatched_count\": len(mismatched),\n"
        "        \"missing\": missing,\n"
        "        \"mismatched\": mismatched,\n"
        "        \"healthy\": (len(missing) == 0 and len(mismatched) == 0),\n"
        "    }\n"
    ),
    "ring_core/export_markdown.py": (
        "from ring_core.models import utc_now_iso\n\n\n"
        "def render_memory_ledger_markdown(room_id: str, memories: list[dict]) -> str:\n"
        "    lines = [\n"
        "        f\"# Smackdown Ring Memory Ledger — `{room_id}`\",\n"
        "        f\"Exported: {utc_now_iso()}\",\n"
        "        \"\",\n"
        "    ]\n"
        "    for m in memories:\n"
        "        pin_badge = \" [PINNED]\" if m.get(\"pinned\") else \"\"\n"
        "        sup_badge = f\" [SUPERSEDED by {m.get('superseded_by_id')}]\" if m.get(\"superseded_by_id\") else \"\"\n"
        "        lines.append(f\"- **`{m.get('memory_id')}`** `[{m.get('kind')}]`{pin_badge}{sup_badge} ({m.get('author_id')}): {m.get('summary')}\")\n"
        "    return \"\\n\".join(lines)\n"
    ),
    "ops/prune_backups.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "def prune_old_backups(backups_dir: Path, keep: int = 10) -> dict:\n"
        "    safe_keep = max(1, int(keep))\n"
        "    if not backups_dir.exists():\n"
        "        return {\"pruned\": 0, \"kept\": 0}\n"
        "    snaps = sorted(backups_dir.glob(\"ring_state_*.json\"))\n"
        "    if len(snaps) <= safe_keep:\n"
        "        return {\"pruned\": 0, \"kept\": len(snaps)}\n"
        "    to_remove = snaps[: len(snaps) - safe_keep]\n"
        "    removed = 0\n"
        "    for p in to_remove:\n"
        "        try:\n"
        "            p.unlink()\n"
        "            removed += 1\n"
        "        except OSError:\n"
        "            pass\n"
        "    return {\"pruned\": removed, \"kept\": len(snaps) - removed}\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"Prune old state backups\")\n"
        "    parser.add_argument(\"--keep\", type=int, default=10)\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    print(json.dumps(prune_old_backups(root / \"backups\", keep=args.keep), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/export_ledger.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n"
        "from ring_core.export_markdown import render_memory_ledger_markdown\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"Export room memory ledger to Markdown\")\n"
        "    parser.add_argument(\"--room\", default=\"main-ring\")\n"
        "    parser.add_argument(\"--out\", default=None)\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    memories = []\n"
        "    if state_file.exists():\n"
        "        data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "        memories = [m for m in (data.get(\"memories\") or []) if m.get(\"room_id\") == args.room]\n"
        "    md = render_memory_ledger_markdown(args.room, memories)\n"
        "    if args.out:\n"
        "        out_path = Path(args.out)\n"
        "        out_path.parent.mkdir(parents=True, exist_ok=True)\n"
        "        out_path.write_text(md, encoding=\"utf-8\")\n"
        "        print(f\"Wrote ledger: {out_path}\")\n"
        "    else:\n"
        "        print(md)\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/check_artifacts.py": (
        "import json\n"
        "from pathlib import Path\n\n"
        "from ring_core.integrity_check import verify_artifacts_on_disk\n\n\n"
        "def main() -> None:\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    artifacts = {}\n"
        "    if state_file.exists():\n"
        "        data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "        artifacts = data.get(\"artifacts\") or {}\n"
        "    print(json.dumps(verify_artifacts_on_disk(artifacts), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "docs/RUNBOOK.md": (
        "# Smackdown Ring Operations Runbook\n\n"
        "## Start & Verify\n"
        "- Run `bash ops/verify_ring.sh` to compile all modules and run unit tests.\n"
        "- Run `bash ops/start_ring.sh` to start the persistent hub on port `8000`.\n\n"
        "## Recovery & Backups\n"
        "- Snapshots live in `backups/` and `backups/snapshots/`.\n"
        "- Journal events live in `ring_journal.jsonl` and can be verified via `/memory/verify`.\n"
    ),
    "test_batch3.py": (
        "import hashlib\n"
        "from pathlib import Path\n"
        "import tempfile\n"
        "import unittest\n\n"
        "from ops.prune_backups import prune_old_backups\n"
        "from ring_core.conflict_detector import detect_duplicate_summaries\n"
        "from ring_core.export_markdown import render_memory_ledger_markdown\n"
        "from ring_core.integrity_check import verify_artifacts_on_disk\n"
        "from ring_core.memory_index import find_by_tags, index_memories_by_tag\n"
        "from ring_core.room_digest import build_room_digest\n\n\n"
        "class TestSmackdownBatch3(unittest.TestCase):\n"
        "    def test_index_digest_conflicts_artifacts_ledger_and_prune(self) -> None:\n"
        "        mems = [\n"
        "            {\"memory_id\": \"m-1\", \"author_id\": \"A\", \"kind\": \"fact\", \"summary\": \"Same line\", \"room_id\": \"main-ring\", \"tags\": [\"db\", \"core\"], \"pinned\": True},\n"
        "            {\"memory_id\": \"m-2\", \"author_id\": \"B\", \"kind\": \"fact\", \"summary\": \"Same line\", \"room_id\": \"main-ring\", \"tags\": [\"db\"], \"pinned\": False},\n"
        "        ]\n"
        "        idx = index_memories_by_tag(mems)\n"
        "        self.assertEqual(len(idx[\"db\"]), 2)\n"
        "        self.assertEqual(len(find_by_tags(mems, [\"db\", \"core\"], match_all=True)), 1)\n"
        "        self.assertEqual(len(detect_duplicate_summaries(mems)), 1)\n\n"
        "        digest = build_room_digest(\"main-ring\", [{\"room_id\": \"main-ring\", \"author_id\": \"A\", \"message_id\": \"msg-1\"}], mems, [])\n"
        "        self.assertEqual(digest[\"message_count\"], 1)\n\n"
        "        md = render_memory_ledger_markdown(\"main-ring\", mems)\n"
        "        self.assertIn(\"m-1\", md)\n\n"
        "        with tempfile.TemporaryDirectory() as tmp:\n"
        "            root = Path(tmp)\n"
        "            f = root / \"sample.txt\"\n"
        "            f.write_bytes(b\"payload\")\n"
        "            h = hashlib.sha256(b\"payload\").hexdigest()\n"
        "            rep = verify_artifacts_on_disk({\"a-1\": {\"stored_path\": str(f), \"sha256\": h}})\n"
        "            self.assertTrue(rep[\"healthy\"])\n\n"
        "            bdir = root / \"backups\"\n"
        "            bdir.mkdir()\n"
        "            for i in range(5):\n"
        "                (bdir / f\"ring_state_2026010{i}T000000Z_abc.json\").write_text(\"{}\", encoding=\"utf-8\")\n"
        "            pr = prune_old_backups(bdir, keep=2)\n"
        "            self.assertEqual(pr[\"pruned\"], 3)\n"
        "            self.assertEqual(pr[\"kept\"], 2)\n\n\n"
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

    print(f"WROTE & COMPILED {len(created)} FILES (BATCH 3):")
    for item in created:
        print(f"  - {item}")

    proc = subprocess.run([sys.executable, "-m", "unittest", "discover", "-v"], cwd=ROOT)
    if proc.returncode != 0:
        sys.exit(proc.returncode)


if __name__ == "__main__":
    main()
