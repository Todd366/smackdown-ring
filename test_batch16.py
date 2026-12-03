from pathlib import Path
import tempfile
import unittest


from ring_core.backup_inventory import list_backup_snapshots
from ring_core.handoff_checklist import build_handoff_items
from ring_core.memory_context_pack import assemble_context_pack
from ring_core.message_search import search_messages
from ring_core.safe_json_write import write_json_atomic


class TestSmackdownBatch16(unittest.TestCase):
    def test_context_pack_checklist_backups_search_and_atomic_write(self) -> None:
        mems = [
            {"memory_id": "m1", "room_id": "main-ring", "kind": "rule", "summary": "No API keys needed", "pinned": True},
            {"memory_id": "m2", "room_id": "main-ring", "kind": "decision", "summary": "Use JSONL + atomic JSON", "pinned": False},
        ]
        pack = assemble_context_pack("main-ring", mems)
        self.assertEqual(len(pack["pinned"]), 1)
        self.assertEqual(len(pack["recent"]), 1)

        items = build_handoff_items("main-ring", mems)
        self.assertEqual(len(items), 2)

        msgs = [{"room_id": "main-ring", "content": "Journal replay succeeded"}]
        self.assertEqual(len(search_messages(msgs, "replay")), 1)

        with tempfile.TemporaryDirectory() as tmp:
            bdir = Path(tmp) / "backups"
            bdir.mkdir()
            (bdir / "ring_state_20261203T000000Z_x.json").write_text("{}", encoding="utf-8")
            self.assertEqual(len(list_backup_snapshots(bdir)), 1)

            out = Path(tmp) / "nested" / "out.json"
            write_json_atomic(out, {"ok": True})
            self.assertTrue(out.exists())


if __name__ == "__main__":
    unittest.main()
