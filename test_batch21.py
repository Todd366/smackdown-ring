from pathlib import Path
import tempfile
import unittest


from ring_core.bool_parser import parse_bool_flag
from ring_core.journal_line_stats import journal_file_metrics
from ring_core.memory_kind_counts import count_active_by_kind
from ring_core.relay_batch_builder import build_relay_batch
from ring_core.room_thread_list import list_room_threads


class TestSmackdownBatch21(unittest.TestCase):
    def test_kind_counts_relay_batch_journal_metrics_threads_and_bool(self) -> None:
        mems = [{"memory_id": "m1", "kind": "rule", "room_id": "main-ring"}]
        counts = count_active_by_kind(mems, room_id="main-ring")
        self.assertEqual(counts["rule"], 1)

        batch = build_relay_batch("main-ring", "SYS-A", ["SYS-B", "SYS-B"], "Sync")
        self.assertEqual(batch["target_count"], 1)

        msgs = [{"room_id": "main-ring", "thread_id": "thr-1"}]
        self.assertEqual(list_room_threads(msgs, "main-ring"), ["thr-1"])

        self.assertTrue(parse_bool_flag("true"))
        self.assertFalse(parse_bool_flag("0"))

        with tempfile.TemporaryDirectory() as tmp:
            jp = Path(tmp) / "j.jsonl"
            jp.write_text('{"a":1}\n', encoding="utf-8")
            m = journal_file_metrics(jp)
            self.assertEqual(m["non_empty_lines"], 1)


if __name__ == "__main__":
    unittest.main()
