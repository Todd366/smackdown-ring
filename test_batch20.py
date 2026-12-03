import unittest


from ring_core.memory_recent_pinned import recent_pinned_memories
from ring_core.participant_lookup import get_participant_record
from ring_core.session_handoff_card import build_handoff_card
from ring_core.slug_helper import to_safe_slug
from ring_core.state_counts import collection_sizes


class TestSmackdownBatch20(unittest.TestCase):
    def test_recent_pins_handoff_card_counts_lookup_and_slug(self) -> None:
        mems = [{"memory_id": "m1", "room_id": "main-ring", "pinned": True}]
        pins = recent_pinned_memories(mems, room_id="main-ring", limit=5)
        self.assertEqual(len(pins), 1)

        card = build_handoff_card("main-ring", "SYS-A", "SYS-B", 1, "Ready")
        self.assertEqual(card["to_agent"], "SYS-B")

        sizes = collection_sizes({"memories": mems})
        self.assertEqual(sizes["memories"], 1)

        rec = get_participant_record({"SYS-A": {"status": "active"}}, "SYS-A")
        self.assertEqual(rec["status"], "active")

        self.assertEqual(to_safe_slug("Main Ring / v1"), "main-ring-v1")


if __name__ == "__main__":
    unittest.main()
