from pathlib import Path
import py_compile
import subprocess
import sys

ROOT = Path(__file__).resolve().parent

test_batch2_src = """from pathlib import Path
import tempfile
import unittest

from ops.backup_snapshot import run_snapshot
from ops.restore_snapshot import restore_from_snapshot
from ring_core.challenges import ChallengeRecord
from ring_core.consensus import tally_positions
from ring_core.handoff import build_handoff_pack
from ring_core.memory_graph import build_memory_lineage, filter_active_head_memories
from ring_core.retention import archive_old_messages


class TestSmackdownBatch2(unittest.TestCase):
    def test_challenges_handoff_retention_lineage_consensus_and_snapshots(self) -> None:
        ch = ChallengeRecord(
            challenge_id="chl-001",
            challenger_id="SYS-A",
            defender_id="SYS-B",
            topic="Memory persistence under crash",
        )
        resolved = ch.resolve("Journal + SHA-256 snapshot + rolling backups verified")
        self.assertEqual(resolved["status"], "resolved")

        mems = [
            {
                "memory_id": "mem-1",
                "author_id": "SYS-A",
                "kind": "decision",
                "summary": "v1 rule",
                "room_id": "main-ring",
                "tags": ["memory"],
                "pinned": False,
                "superseded_by_id": "mem-2",
            },
            {
                "memory_id": "mem-2",
                "author_id": "SYS-B",
                "kind": "rule",
                "summary": "v2 pinned rule",
                "room_id": "main-ring",
                "tags": ["memory"],
                "pinned": True,
            },
        ]
        lineage = build_memory_lineage(mems, "mem-1")
        self.assertTrue(lineage["found"])
        self.assertEqual(len(lineage["descendants"]), 1)

        heads = filter_active_head_memories(mems, room_id="main-ring")
        self.assertEqual(len(heads), 1)
        self.assertEqual(heads[0]["memory_id"], "mem-2")

        tally = tally_positions(mems, "memory")
        self.assertEqual(tally["active_entries"], 1)

        msgs = [{"author_id": "SYS-A", "content": f"msg-{i}"} for i in range(5)]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            kept, archived = archive_old_messages(
                msgs, keep_recent=2, archive_path=root / "archive.jsonl"
            )
            self.assertEqual(len(kept), 2)
            self.assertEqual(archived, 3)

            pack = build_handoff_pack("main-ring", "SYS-C", mems, kept, [])
            self.assertIn("SESSION HANDOFF -> SYS-C", pack["handoff_markdown"])

            (root / "ring_state.json").write_text('{"memories":[]}', encoding="utf-8")
            (root / "ring_state.sha256").write_text("abc  ring_state.json\\n", encoding="utf-8")
            (root / "ring_journal.jsonl").write_text('{"event_type":"init"}\\n', encoding="utf-8")
            snap = run_snapshot(root, label="test")
            (root / "ring_state.json").write_text("corrupt", encoding="utf-8")
            restored = restore_from_snapshot(root, Path(snap["snapshot_dir"]))
            self.assertIn("ring_state.json", restored["files_restored"])


if __name__ == "__main__":
    unittest.main()
"""

(ROOT / "test_batch2.py").write_text(test_batch2_src, encoding="utf-8")

all_py = [
    "ring_core/models.py",
    "ring_core/store.py",
    "ring_core/config.py",
    "ring_core/memory_query.py",
    "ring_core/audit.py",
    "ring_core/relay_formatter.py",
    "ring_core/workspace_ops.py",
    "ring_core/challenges.py",
    "ring_core/handoff.py",
    "ring_core/retention.py",
    "ring_core/memory_graph.py",
    "ring_core/consensus.py",
    "ops/export_bundle.py",
    "ops/backup_snapshot.py",
    "ops/restore_snapshot.py",
    "ops/status_report.py",
    "app.py",
    "relay_cli.py",
    "test_smackdown_ring.py",
    "test_extensions.py",
    "test_batch2.py",
]
for rel in all_py:
    py_compile.compile(str(ROOT / rel), doraise=True)
print(f"ALL {len(all_py)} PYTHON FILES COMPILED OK")

proc = subprocess.run([sys.executable, "-m", "unittest", "discover", "-v"], cwd=ROOT)
if proc.returncode != 0:
    sys.exit(proc.returncode)
