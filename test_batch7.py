import unittest


from ring_core.event_filter import filter_journal_events
from ring_core.memory_aging import partition_memories_by_pin_and_age
from ring_core.memory_sync import clone_memories_to_room
from ring_core.session_brief import format_quick_brief
from ring_core.thread_digest import build_thread_digest


class TestSmackdownBatch7(unittest.TestCase):
    def test_aging_thread_digest_sync_filter_and_brief(self) -> None:
        mems = [
            {"memory_id": "m1", "room_id": "main-ring", "thread_id": "t1", "kind": "rule", "summary": "Pin core rules", "pinned": True, "created_at": "2026-12-01T00:00:00Z"},
            {"memory_id": "m2", "room_id": "main-ring", "thread_id": "t1", "kind": "fact", "summary": "Note 1", "pinned": False, "created_at": "2026-12-02T00:00:00Z"},
            {"memory_id": "m3", "room_id": "main-ring", "thread_id": "t1", "kind": "fact", "summary": "Note 2", "pinned": False, "created_at": "2026-12-03T00:00:00Z"},
        ]
        aged = partition_memories_by_pin_and_age(mems, recent_unpinned_limit=1)
        self.assertEqual(aged["aged_count"], 1)

        msgs = [{"room_id": "main-ring", "thread_id": "t1", "author_id": "SYS-A", "content": "Starting thread"}]
        td = build_thread_digest("main-ring", "t1", msgs, mems)
        self.assertEqual(td["message_count"], 1)

        synced, cloned = clone_memories_to_room(mems, "main-ring", "arch-room", pinned_only=True)
        self.assertEqual(cloned, 1)
        self.assertEqual(len(synced), 4)

        evts = filter_journal_events(
            [{"event_type": "memory_committed", "recorded_at": "2026-12-03T01:00:00Z"}],
            event_type="memory_committed",
        )
        self.assertEqual(len(evts), 1)

        brief = format_quick_brief("main-ring", mems)
        self.assertIn("Pin core rules", brief)


if __name__ == "__main__":
    unittest.main()
