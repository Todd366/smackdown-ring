import unittest


from ring_core.journal_seq_range import event_seq_bounds
from ring_core.memory_recent_by_author import recent_memories_by_author
from ring_core.relay_target_validator import filter_valid_targets
from ring_core.room_project_count import count_room_projects
from ring_core.suffix_stripper import strip_suffix_casefold


class TestSmackdownBatch32(unittest.TestCase):
    def test_author_mems_target_validator_seq_bounds_room_projs_and_suffix(self) -> None:
        mems = [{"memory_id": "m1", "author_id": "SYS-A", "room_id": "main-ring"}]
        got = recent_memories_by_author(mems, "SYS-A", room_id="main-ring", limit=5)
        self.assertEqual(len(got), 1)

        valid, invalid = filter_valid_targets(["SYS-A", "UNKNOWN"], {"SYS-A"})
        self.assertEqual(valid, ["SYS-A"])
        self.assertEqual(invalid, ["UNKNOWN"])

        bounds = event_seq_bounds([{"seq": 1}, {"seq": 4}])
        self.assertEqual(bounds["min_seq"], 1)
        self.assertEqual(bounds["max_seq"], 4)

        projs = {"p1": {"room_id": "main-ring"}, "p2": {"room_id": "other"}}
        self.assertEqual(count_room_projects(projs, "main-ring"), 1)

        self.assertEqual(strip_suffix_casefold("notes.MD", ".md"), "notes")


if __name__ == "__main__":
    unittest.main()
