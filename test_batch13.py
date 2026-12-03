import unittest


from ring_core.digest_renderer import render_room_digest_text
from ring_core.env_check import inspect_ring_environment
from ring_core.journal_sequence import verify_monotonic_journal_ids
from ring_core.memory_batch_ops import select_by_ids
from ring_core.room_activity import recent_room_events


class TestSmackdownBatch13(unittest.TestCase):
    def test_select_by_ids_activity_sequence_digest_and_env(self) -> None:
        mems = [{"memory_id": "m1", "room_id": "main-ring", "author_id": "A", "summary": "S1"}]
        picked = select_by_ids(mems, ["m1", "missing"])
        self.assertEqual(len(picked), 1)

        msgs = [{"message_id": "msg1", "room_id": "main-ring", "author_id": "A", "content": "Hi"}]
        evts = recent_room_events(msgs, mems, "main-ring", limit=10)
        self.assertEqual(len(evts), 2)

        seq = verify_monotonic_journal_ids([{"event_id": "e1", "event_type": "init"}])
        self.assertTrue(seq["ok"])

        line = render_room_digest_text({
            "room_id": "main-ring",
            "message_count": 1,
            "active_memory_count": 1,
            "pinned_memory_count": 0,
            "participants_seen": ["A"],
        })
        self.assertIn("main-ring", line)

        env = inspect_ring_environment()
        self.assertIn("RING_PORT", env)


if __name__ == "__main__":
    unittest.main()
