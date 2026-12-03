import unittest


from ring_core.journal_event_count import count_journal_events
from ring_core.memory_recent_by_kind_and_room import recent_memories_filtered
from ring_core.relay_participant_ids import list_participant_ids
from ring_core.room_memory_count import count_active_room_memories
from ring_core.whitespace_collapse import collapse_whitespace


class TestSmackdownBatch30(unittest.TestCase):
    def test_filtered_mems_pids_event_count_room_mem_count_and_whitespace(self) -> None:
        mems = [{"memory_id": "m1", "kind": "rule", "room_id": "main-ring", "summary": "Keep local"}]
        got = recent_memories_filtered(mems, kind="rule", room_id="main-ring", limit=5)
        self.assertEqual(len(got), 1)

        pids = list_participant_ids({"SYS-B": {}, "SYS-A": {}})
        self.assertEqual(pids, ["SYS-A", "SYS-B"])

        self.assertEqual(count_journal_events([{"event_type": "x"}, "bad"]), 1)
        self.assertEqual(count_active_room_memories(mems, "main-ring"), 1)
        self.assertEqual(collapse_whitespace("  a   b\n\tc  "), "a b c")


if __name__ == "__main__":
    unittest.main()
