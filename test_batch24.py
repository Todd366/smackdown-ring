import unittest


from ring_core.memory_recent_checkpoints import recent_checkpoints
from ring_core.relay_retry_queue import queue_failed_targets
from ring_core.room_message_counts import message_counts_by_room
from ring_core.state_version_check import inspect_state_version
from ring_core.string_list_clean import clean_string_list


class TestSmackdownBatch24(unittest.TestCase):
    def test_checkpoints_retry_queue_state_ver_room_counts_and_clean_list(self) -> None:
        mems = [{"memory_id": "m1", "kind": "checkpoint", "room_id": "main-ring", "summary": "CP1"}]
        cps = recent_checkpoints(mems, room_id="main-ring", limit=5)
        self.assertEqual(len(cps), 1)

        retry = queue_failed_targets(["A", "B", "C"], {"A"})
        self.assertEqual(retry, ["B", "C"])

        ver = inspect_state_version({"version": 1, "memories": mems})
        self.assertTrue(ver["has_version"])

        rc = message_counts_by_room([{"room_id": "main-ring"}, {"room_id": "main-ring"}])
        self.assertEqual(rc["main-ring"], 2)

        cleaned = clean_string_list([" x ", "", None, "x", "y"])
        self.assertEqual(cleaned, ["x", "y"])


if __name__ == "__main__":
    unittest.main()
