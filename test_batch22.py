from pathlib import Path
import tempfile
import unittest


from ring_core.backup_latest_helper import latest_backup_path
from ring_core.list_chunker import chunk_items
from ring_core.memory_recent_decisions import recent_decisions
from ring_core.project_lookup import get_project_record
from ring_core.session_status_card import build_session_status


class TestSmackdownBatch22(unittest.TestCase):
    def test_decisions_session_status_latest_backup_project_lookup_and_chunker(self) -> None:
        mems = [{"memory_id": "m1", "kind": "decision", "room_id": "main-ring", "summary": "Use JSONL"}]
        decs = recent_decisions(mems, room_id="main-ring", limit=5)
        self.assertEqual(len(decs), 1)

        st = build_session_status("sess-1", "main-ring", 1, 0)
        self.assertEqual(st["session_id"], "sess-1")

        proj = get_project_record({"p1": {"title": "Ring"}}, "p1")
        self.assertEqual(proj["title"], "Ring")

        self.assertEqual(len(chunk_items([1, 2, 3, 4, 5], size=2)), 3)

        with tempfile.TemporaryDirectory() as tmp:
            bdir = Path(tmp)
            (bdir / "ring_state_20261203T000001Z_a.json").write_text("{}", encoding="utf-8")
            (bdir / "ring_state_20261203T000002Z_b.json").write_text("{}", encoding="utf-8")
            latest = latest_backup_path(bdir)
            self.assertIsNotNone(latest)
            self.assertIn("000002Z_b", latest.name)


if __name__ == "__main__":
    unittest.main()
