import hashlib
from pathlib import Path
import tempfile
import unittest

from ops.prune_backups import prune_old_backups
from ring_core.conflict_detector import detect_duplicate_summaries
from ring_core.export_markdown import render_memory_ledger_markdown
from ring_core.integrity_check import verify_artifacts_on_disk
from ring_core.memory_index import find_by_tags, index_memories_by_tag
from ring_core.room_digest import build_room_digest


class TestSmackdownBatch3(unittest.TestCase):
    def test_index_digest_conflicts_artifacts_ledger_and_prune(self) -> None:
        mems = [
            {"memory_id": "m-1", "author_id": "A", "kind": "fact", "summary": "Same line", "room_id": "main-ring", "tags": ["db", "core"], "pinned": True},
            {"memory_id": "m-2", "author_id": "B", "kind": "fact", "summary": "Same line", "room_id": "main-ring", "tags": ["db"], "pinned": False},
        ]
        idx = index_memories_by_tag(mems)
        self.assertEqual(len(idx["db"]), 2)
        self.assertEqual(len(find_by_tags(mems, ["db", "core"], match_all=True)), 1)
        self.assertEqual(len(detect_duplicate_summaries(mems)), 1)

        digest = build_room_digest("main-ring", [{"room_id": "main-ring", "author_id": "A", "message_id": "msg-1"}], mems, [])
        self.assertEqual(digest["message_count"], 1)

        md = render_memory_ledger_markdown("main-ring", mems)
        self.assertIn("m-1", md)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            f = root / "sample.txt"
            f.write_bytes(b"payload")
            h = hashlib.sha256(b"payload").hexdigest()
            rep = verify_artifacts_on_disk({"a-1": {"stored_path": str(f), "sha256": h}})
            self.assertTrue(rep["healthy"])

            bdir = root / "backups"
            bdir.mkdir()
            for i in range(5):
                (bdir / f"ring_state_2026010{i}T000000Z_abc.json").write_text("{}", encoding="utf-8")
            pr = prune_old_backups(bdir, keep=2)
            self.assertEqual(pr["pruned"], 3)
            self.assertEqual(pr["kept"], 2)


if __name__ == "__main__":
    unittest.main()
