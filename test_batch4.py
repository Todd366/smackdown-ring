from pathlib import Path
import tempfile
import unittest

from ring_core.memory_recall import rank_memories
from ring_core.participant_health import summarize_participants
from ring_core.portability import export_memory_pack, merge_imported_memories
from ring_core.redact import redact_sensitive_tokens
from ring_core.thread_tracker import summarize_threads


class TestSmackdownBatch4(unittest.TestCase):
    def test_recall_threads_portability_participants_and_redaction(self) -> None:
        mems = [
            {"memory_id": "m-1", "author_id": "A", "kind": "rule", "summary": "Always keep journal intact", "room_id": "main-ring", "tags": ["journal"], "pinned": True},
            {"memory_id": "m-2", "author_id": "B", "kind": "fact", "summary": "Journal replay tested", "room_id": "main-ring", "tags": ["journal"], "pinned": False},
        ]
        ranked = rank_memories(mems, query="journal", room_id="main-ring", limit=5)
        self.assertEqual(ranked[0]["memory_id"], "m-1")

        msgs = [
            {"message_id": "msg-1", "author_id": "A", "room_id": "main-ring", "thread_id": "t-1", "created_at": "2026-12-03T00:00:00Z"},
            {"message_id": "msg-2", "author_id": "B", "room_id": "main-ring", "thread_id": "t-1", "created_at": "2026-12-03T00:01:00Z"},
        ]
        threads = summarize_threads(msgs, room_id="main-ring")
        self.assertEqual(threads[0]["message_count"], 2)

        pack = export_memory_pack(mems, room_id="main-ring")
        merged, added = merge_imported_memories(mems, pack)
        self.assertEqual(added, 0)
        self.assertEqual(len(merged), 2)

        parts = {"A": {"platform_name": "AI", "status": "active", "connection_mode": "manual_relay"}}
        ps = summarize_participants(parts, msgs)
        self.assertEqual(ps[0]["messages_posted"], 1)

        redacted = redact_sensitive_tokens("Bearer secret_token_1234567890")
        self.assertIn("[REDACTED_TOKEN]", redacted)


if __name__ == "__main__":
    unittest.main()
