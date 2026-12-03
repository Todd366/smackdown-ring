from pathlib import Path
import tempfile
import unittest


from ring_core.journal_compactor import compact_journal_file
from ring_core.memory_tags import normalize_tags, top_tags
from ring_core.message_filter import filter_messages
from ring_core.metrics_snapshot import capture_metrics
from ring_core.session_continuity import build_continuity_anchor


class TestSmackdownBatch10(unittest.TestCase):
    def test_tags_continuity_compactor_messages_and_metrics(self) -> None:
        self.assertEqual(normalize_tags([" Core ", "core", "MEMORY"]), ["core", "memory"])
        mems = [{"memory_id": "m1", "tags": ["core"], "pinned": True}]
        self.assertEqual(top_tags(mems, limit=5)[0], ("core", 1))

        anchor = build_continuity_anchor("main-ring", "SYS-A", "Keep memory persistent", ["Rule 1"])
        self.assertEqual(anchor["pinned_count"], 1)

        msgs = [{"room_id": "main-ring", "author_id": "SYS-A", "content": "hi"}]
        self.assertEqual(len(filter_messages(msgs, room_id="main-ring")), 1)

        snap = capture_metrics({"memories": mems, "messages": msgs})
        self.assertEqual(snap["memories_pinned"], 1)

        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "j.jsonl"
            dst = Path(tmp) / "clean.jsonl"
            src.write_text('{"event_type":"x"}\nnot-json\n', encoding="utf-8")
            res = compact_journal_file(src, dst)
            self.assertEqual(res["kept_events"], 1)
            self.assertEqual(res["malformed_skipped"], 1)


if __name__ == "__main__":
    unittest.main()
