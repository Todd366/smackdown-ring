from pathlib import Path
import tempfile
import unittest

from ring_core.checkpoint_builder import compose_checkpoint_summary
from ring_core.journal_stats import summarize_journal_events
from ring_core.memory_timeline import timeline_entries
from ring_core.relay_batch import build_multi_target_relay_bundle
from ring_core.schema_check import validate_state_envelope


class TestSmackdownBatch5(unittest.TestCase):
    def test_timeline_checkpoint_relay_batch_journal_and_schema(self) -> None:
        mems = [
            {"memory_id": "m1", "room_id": "main-ring", "summary": "Rule A", "pinned": True, "created_at": "2026-12-01T00:00:00Z"},
            {"memory_id": "m2", "room_id": "main-ring", "summary": "Fact B", "pinned": False, "created_at": "2026-12-03T00:00:00Z"},
        ]
        tl = timeline_entries(mems, room_id="main-ring", since_iso="2026-12-02T00:00:00Z")
        self.assertEqual(len(tl), 1)

        cp = compose_checkpoint_summary("main-ring", mems)
        self.assertIn("Rule A", cp)

        bundle = build_multi_target_relay_bundle("msg-1", "main-ring", "hello", ["SYS-A", "SYS-B"], mems, [])
        self.assertEqual(bundle["target_count"], 2)

        ok, errs = validate_state_envelope({"participants": {}, "projects": {}, "artifacts": {}, "messages": [], "memories": []})
        self.assertTrue(ok)
        self.assertEqual(errs, [])

        with tempfile.TemporaryDirectory() as tmp:
            jp = Path(tmp) / "ring_journal.jsonl"
            jp.write_text('{"event_type":"memory_committed"}\n', encoding="utf-8")
            js = summarize_journal_events(jp)
            self.assertEqual(js["valid_events"], 1)


if __name__ == "__main__":
    unittest.main()
