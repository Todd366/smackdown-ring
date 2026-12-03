from pathlib import Path
import tempfile
import unittest


from ring_core.audit_tail import read_recent_journal_lines
from ring_core.memory_dedup_exact import deduplicate_exact_memories
from ring_core.relay_filter import filter_relay_targets
from ring_core.room_briefing import render_full_room_briefing
from ring_core.state_validator import check_memory_records


class TestSmackdownBatch15(unittest.TestCase):
    def test_dedup_briefing_validator_relay_filter_and_tail(self) -> None:
        mems = [
            {"memory_id": "m1", "room_id": "main-ring", "kind": "rule", "summary": "Keep journal", "pinned": True},
            {"memory_id": "m2", "room_id": "main-ring", "kind": "rule", "summary": "Keep journal", "pinned": True},
        ]
        deduped, removed = deduplicate_exact_memories(mems)
        self.assertEqual(removed, 1)
        self.assertEqual(len(deduped), 1)

        brief = render_full_room_briefing("main-ring", deduped, [])
        self.assertIn("ROOM BRIEFING: main-ring", brief)

        chk = check_memory_records(deduped)
        self.assertTrue(chk["clean"])

        targets = filter_relay_targets(["A", "B", "A"], active_participant_ids={"A"})
        self.assertEqual(targets, ["A"])

        with tempfile.TemporaryDirectory() as tmp:
            jp = Path(tmp) / "j.jsonl"
            jp.write_text('{"event_type":"ok"}\n', encoding="utf-8")
            self.assertEqual(len(read_recent_journal_lines(jp, limit=5)), 1)


if __name__ == "__main__":
    unittest.main()
