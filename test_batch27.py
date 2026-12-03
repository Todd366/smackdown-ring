import unittest


from ring_core.journal_first_event import get_first_journal_event
from ring_core.list_reverse_safe import reversed_copy
from ring_core.memory_pin_counts import pinned_vs_unpinned
from ring_core.memory_superseded_list import list_superseded_memories
from ring_core.relay_ack_summary import summarize_relay_acks


class TestSmackdownBatch27(unittest.TestCase):
    def test_superseded_acks_first_event_pin_counts_and_reverse(self) -> None:
        mems = [
            {"memory_id": "m1", "room_id": "main-ring", "pinned": True, "superseded_by_id": "m2"},
            {"memory_id": "m2", "room_id": "main-ring", "pinned": False},
        ]
        sup = list_superseded_memories(mems, room_id="main-ring")
        self.assertEqual(len(sup), 1)

        acks = summarize_relay_acks([{"acked": True}, {"acked": False}])
        self.assertEqual(acks["acked"], 1)
        self.assertEqual(acks["pending"], 1)

        first = get_first_journal_event([{"event_type": "init"}, {"event_type": "next"}])
        self.assertEqual(first["event_type"], "init")

        pc = pinned_vs_unpinned(mems, room_id="main-ring")
        self.assertEqual(pc["active_total"], 1)
        self.assertEqual(pc["unpinned"], 1)

        self.assertEqual(reversed_copy([1, 2, 3]), [3, 2, 1])


if __name__ == "__main__":
    unittest.main()
