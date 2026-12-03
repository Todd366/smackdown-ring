from pathlib import Path
import tempfile
import unittest


from ring_core.checkpoint_chain import extract_checkpoints
from ring_core.diagnostics_bundle import assemble_diagnostics
from ring_core.memory_priority import prioritize_memories
from ring_core.relay_ack import build_relay_receipt
from ring_core.workspace_guard import is_safe_workspace_path


class TestSmackdownBatch12(unittest.TestCase):
    def test_priority_receipt_guard_checkpoints_and_diagnostics(self) -> None:
        mems = [
            {"memory_id": "m1", "room_id": "main-ring", "kind": "fact", "pinned": False, "summary": "F"},
            {"memory_id": "m2", "room_id": "main-ring", "kind": "rule", "pinned": True, "summary": "R"},
            {"memory_id": "m3", "room_id": "main-ring", "kind": "checkpoint", "pinned": False, "summary": "CP"},
        ]
        ordered = prioritize_memories(mems, room_id="main-ring")
        self.assertEqual(ordered[0]["memory_id"], "m2")

        cps = extract_checkpoints(mems, room_id="main-ring")
        self.assertEqual(len(cps), 1)

        rcpt = build_relay_receipt("msg-1", "SYS-B")
        self.assertEqual(rcpt["status"], "delivered")

        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / "root"
            inside = base / "sub"
            outside = Path(tmp) / "outside"
            inside.mkdir(parents=True)
            outside.mkdir()
            self.assertTrue(is_safe_workspace_path(base, inside))
            self.assertFalse(is_safe_workspace_path(base, outside))

        diag = assemble_diagnostics({"ok": True}, {"total": 3}, {"valid_events": 1})
        self.assertEqual(diag["memory_stats"]["total"], 3)


if __name__ == "__main__":
    unittest.main()
