import unittest


from ring_core.env_int_parser import parse_int_env
from ring_core.memory_recent_outcomes import recent_challenge_outcomes
from ring_core.relay_delivery_stats import summarize_delivery_results
from ring_core.room_participant_list import list_room_authors
from ring_core.state_empty_check import is_state_empty


class TestSmackdownBatch25(unittest.TestCase):
    def test_outcomes_delivery_stats_empty_check_room_authors_and_int_env(self) -> None:
        mems = [{"memory_id": "m1", "kind": "challenge_outcome", "room_id": "main-ring", "author_id": "SYS-A"}]
        outs = recent_challenge_outcomes(mems, room_id="main-ring", limit=5)
        self.assertEqual(len(outs), 1)

        stats = summarize_delivery_results([{"ok": True}, {"ok": False}])
        self.assertEqual(stats["succeeded"], 1)
        self.assertEqual(stats["failed"], 1)

        self.assertFalse(is_state_empty({"memories": mems}))
        self.assertTrue(is_state_empty({}))

        authors = list_room_authors([], mems, "main-ring")
        self.assertEqual(authors, ["SYS-A"])

        self.assertEqual(parse_int_env("25", 10), 25)
        self.assertEqual(parse_int_env("bad", 10), 10)


if __name__ == "__main__":
    unittest.main()
