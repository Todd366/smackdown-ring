from pathlib import Path
import py_compile
import subprocess
import sys

ROOT = Path(__file__).resolve().parent

FILES = {
    "ring_core/memory_recent_decisions.py": (
        "def recent_decisions(memories: list[dict], room_id: str | None = None, limit: int = 10) -> list[dict]:\n"
        "    safe_limit = max(1, int(limit))\n"
        "    matched = [\n"
        "        dict(m) for m in memories\n"
        "        if m.get(\"kind\") == \"decision\"\n"
        "        and not m.get(\"superseded_by_id\")\n"
        "        and (room_id is None or m.get(\"room_id\") == room_id)\n"
        "    ]\n"
        "    return matched[-safe_limit:]\n"
    ),
    "ring_core/session_status_card.py": (
        "from ring_core.models import utc_now_iso\n\n\n"
        "def build_session_status(session_id: str, room_id: str, active_memories: int, pinned_memories: int) -> dict:\n"
        "    return {\n"
        "        \"session_id\": session_id,\n"
        "        \"room_id\": room_id,\n"
        "        \"active_memories\": int(active_memories),\n"
        "        \"pinned_memories\": int(pinned_memories),\n"
        "        \"updated_at\": utc_now_iso(),\n"
        "    }\n"
    ),
    "ring_core/backup_latest_helper.py": (
        "from pathlib import Path\n\n\n"
        "def latest_backup_path(backups_dir: Path) -> Path | None:\n"
        "    if not backups_dir.exists():\n"
        "        return None\n"
        "    snaps = sorted(backups_dir.glob(\"ring_state_*.json\"))\n"
        "    return snaps[-1] if snaps else None\n"
    ),
    "ring_core/project_lookup.py": (
        "def get_project_record(projects: dict[str, dict], project_id: str) -> dict | None:\n"
        "    pid = (project_id or \"\").strip()\n"
        "    if not pid or pid not in projects:\n"
        "        return None\n"
        "    rec = dict(projects[pid])\n"
        "    rec.setdefault(\"project_id\", pid)\n"
        "    return rec\n"
    ),
    "ring_core/list_chunker.py": (
        "from typing import TypeVar\n\n\n"
        "T = TypeVar(\"T\")\n\n\n"
        "def chunk_items(items: list[T], size: int = 10) -> list[list[T]]:\n"
        "    step = max(1, int(size))\n"
        "    return [items[i : i + step] for i in range(0, len(items), step)]\n"
    ),
    "ops/decisions_list.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.memory_recent_decisions import recent_decisions\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"Show recent active decision memories\")\n"
        "    parser.add_argument(\"--room\", default=None)\n"
        "    parser.add_argument(\"--limit\", type=int, default=10)\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    memories = []\n"
        "    if state_file.exists():\n"
        "        data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "        memories = data.get(\"memories\") or []\n"
        "    print(json.dumps(recent_decisions(memories, room_id=args.room, limit=args.limit), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/latest_backup_path.py": (
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.backup_latest_helper import latest_backup_path\n\n\n"
        "def main() -> None:\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    latest = latest_backup_path(root / \"backups\")\n"
        "    print(json.dumps({\"latest_backup\": str(latest.resolve()) if latest else None}, indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/project_show.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.project_lookup import get_project_record\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"Show details for one project\")\n"
        "    parser.add_argument(\"--id\", required=True)\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    projects = {}\n"
        "    if state_file.exists():\n"
        "        data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "        projects = data.get(\"projects\") or {}\n"
        "    print(json.dumps(get_project_record(projects, args.id), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "docs/PERSISTENCE_GUARANTEES.md": (
        "# Smackdown Ring Persistence Guarantees\n\n"
        "- Every state mutation records an append-only event in `ring_journal.jsonl`.\n"
        "- State snapshots are written atomically to `ring_state.json` with SHA-256 verification and rolling backups.\n"
        "- Full journal replay and backup fallback ensure deterministic recovery across restarts and sessions.\n"
    ),
    "test_batch22.py": (
        "from pathlib import Path\n"
        "import tempfile\n"
        "import unittest\n\n\n"
        "from ring_core.backup_latest_helper import latest_backup_path\n"
        "from ring_core.list_chunker import chunk_items\n"
        "from ring_core.memory_recent_decisions import recent_decisions\n"
        "from ring_core.project_lookup import get_project_record\n"
        "from ring_core.session_status_card import build_session_status\n\n\n"
        "class TestSmackdownBatch22(unittest.TestCase):\n"
        "    def test_decisions_session_status_latest_backup_project_lookup_and_chunker(self) -> None:\n"
        "        mems = [{\"memory_id\": \"m1\", \"kind\": \"decision\", \"room_id\": \"main-ring\", \"summary\": \"Use JSONL\"}]\n"
        "        decs = recent_decisions(mems, room_id=\"main-ring\", limit=5)\n"
        "        self.assertEqual(len(decs), 1)\n\n"
        "        st = build_session_status(\"sess-1\", \"main-ring\", 1, 0)\n"
        "        self.assertEqual(st[\"session_id\"], \"sess-1\")\n\n"
        "        proj = get_project_record({\"p1\": {\"title\": \"Ring\"}}, \"p1\")\n"
        "        self.assertEqual(proj[\"title\"], \"Ring\")\n\n"
        "        self.assertEqual(len(chunk_items([1, 2, 3, 4, 5], size=2)), 3)\n\n"
        "        with tempfile.TemporaryDirectory() as tmp:\n"
        "            bdir = Path(tmp)\n"
        "            (bdir / \"ring_state_20261203T000001Z_a.json\").write_text(\"{}\", encoding=\"utf-8\")\n"
        "            (bdir / \"ring_state_20261203T000002Z_b.json\").write_text(\"{}\", encoding=\"utf-8\")\n"
        "            latest = latest_backup_path(bdir)\n"
        "            self.assertIsNotNone(latest)\n"
        "            self.assertIn(\"000002Z_b\", latest.name)\n\n\n"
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

    print(f"WROTE & COMPILED {len(created)} FILES (BATCH 22):")
    for item in created:
        print(f"  - {item}")

    proc = subprocess.run([sys.executable, "-m", "unittest", "discover", "-v"], cwd=ROOT)
    if proc.returncode != 0:
        sys.exit(proc.returncode)


if __name__ == "__main__":
    main()
