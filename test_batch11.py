import unittest


from ring_core.handoff_diff import compare_pin_sets
from ring_core.json_repair import safe_parse_json_object
from ring_core.memory_digest_by_kind import group_memories_by_kind
from ring_core.participant_filter import filter_participants
from ring_core.release_info import release_metadata


class TestSmackdownBatch11(unittest.TestCase):
    def test_kind_groups_pin_diff_participants_json_parse_and_release(self) -> None:
        mems = [
            {"memory_id": "m1", "kind": "rule", "room_id": "main-ring", "summary": "R1"},
            {"memory_id": "m2", "kind": "fact", "room_id": "main-ring", "summary": "F1"},
        ]
        grouped = group_memories_by_kind(mems, room_id="main-ring")
        self.assertEqual(len(grouped["rule"]), 1)

        diff = compare_pin_sets(["R1", "R2"], ["R2", "R3"])
        self.assertEqual(diff["added"], ["R3"])
        self.assertEqual(diff["dropped"], ["R1"])

        parts = {"P1": {"status": "active", "connection_mode": "manual_relay"}}
        self.assertEqual(len(filter_participants(parts, status="active")), 1)

        ok, obj = safe_parse_json_object('{"k": 1}')
        self.assertTrue(ok)
        self.assertEqual(obj, {"k": 1})

        meta = release_metadata()
        self.assertFalse(meta["api_key_required"])


if __name__ == "__main__":
    unittest.main()
