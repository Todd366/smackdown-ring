from pathlib import Path
import tempfile
import unittest


from ring_core.journal_corrupt_lines import find_corrupt_journal_lines
from ring_core.memory_recent_pinned_by_kind import recent_pinned_by_kind
from ring_core.prefix_stripper import strip_prefix_casefold
from ring_core.relay_payload_size import measure_payload_bytes
from ring_core.room_artifact_count import count_room_artifacts


class TestSmackdownBatch31(unittest.TestCase):
    def test_pinned_by_kind_payload_bytes_corrupt_lines_room_arts_and_prefix(self) -> None:
        mems = [{"memory_id": "m1", "kind": "rule", "room_id": "main-ring", "pinned": True}]
        got = recent_pinned_by_kind(mems, "rule", room_id="main-ring", limit=5)
        self.assertEqual(len(got), 1)

        self.assertGreater(measure_payload_bytes({"content": "hello"}), 5)

        arts = {"a1": {"room_id": "main-ring"}, "a2": {"room_id": "other"}}
        self.assertEqual(count_room_artifacts(arts, "main-ring"), 1)

        self.assertEqual(strip_prefix_casefold("RING: Sync", "ring:"), " Sync")

        with tempfile.TemporaryDirectory() as tmp:
            jp = Path(tmp) / "j.jsonl"
            jp.write_text('{"ok":1}\n{bad json\n', encoding="utf-8")
            bad = find_corrupt_journal_lines(jp)
            self.assertEqual(len(bad), 1)
            self.assertEqual(bad[0]["line_number"], 2)


if __name__ == "__main__":
    unittest.main()
