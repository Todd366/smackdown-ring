import unittest


from ring_core.dict_key_filter import pick_dict_keys
from ring_core.journal_type_set import distinct_event_types
from ring_core.memory_recent_unpinned import recent_unpinned_memories
from ring_core.relay_target_filter_mode import targets_by_mode
from ring_core.room_latest_message import latest_room_message


class TestSmackdownBatch28(unittest.TestCase):
    def test_unpinned_mode_targets_event_types_latest_msg_and_pick_keys(self) -> None:
        mems = [{"memory_id": "m1", "room_id": "main-ring", "pinned": False}]
        unp = recent_unpinned_memories(mems, room_id="main-ring", limit=5)
        self.assertEqual(len(unp), 1)

        targs = targets_by_mode({"A": {"mode": "local"}, "B": {"mode": "remote"}}, "local")
        self.assertEqual(targs, ["A"])

        etypes = distinct_event_types([{"event_type": "b"}, {"event_type": "a"}, {"event_type": "a"}])
        self.assertEqual(etypes, ["a", "b"])

        msgs = [{"room_id": "main-ring", "content": "first"}, {"room_id": "main-ring", "content": "second"}]
        last = latest_room_message(msgs, "main-ring")
        self.assertEqual(last["content"], "second")

        picked = pick_dict_keys({"a": 1, "b": 2, "c": 3}, ["a", "c", "missing"])
        self.assertEqual(picked, {"a": 1, "c": 3})


if __name__ == "__main__":
    unittest.main()
