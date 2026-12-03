import unittest


from ring_core.event_counter import top_event_types
from ring_core.memory_lineage_tree import build_supersession_map
from ring_core.memory_pin_toggle import set_memory_pin_state
from ring_core.room_overview import summarize_room
from ring_core.text_snippet import make_snippet


class TestSmackdownBatch19(unittest.TestCase):
    def test_pin_toggle_room_summary_events_lineage_and_snippet(self) -> None:
        mems = [{"memory_id": "m1", "room_id": "main-ring", "pinned": False, "superseded_by_id": "m2"}]
        updated, ok = set_memory_pin_state(mems, "m1", True)
        self.assertTrue(ok)
        self.assertTrue(updated[0]["pinned"])

        smap = build_supersession_map(mems)
        self.assertEqual(smap, {"m1": "m2"})

        rsum = summarize_room("main-ring", updated, [], {})
        self.assertEqual(rsum["room_id"], "main-ring")

        top = top_event_types([{"event_type": "a"}, {"event_type": "a"}, {"event_type": "b"}])
        self.assertEqual(top[0], ("a", 2))

        snip = make_snippet("Hello   world   from   Smackdown   Ring", max_len=20)
        self.assertLessEqual(len(snip), 20)


if __name__ == "__main__":
    unittest.main()
