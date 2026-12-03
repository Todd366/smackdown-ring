from pathlib import Path
import tempfile
import unittest


from ring_core.artifact_index import summarize_artifacts
from ring_core.command_log import append_cli_audit
from ring_core.memory_diff import diff_memory_lists
from ring_core.memory_pin_policy import select_effective_pins
from ring_core.room_registry import discover_rooms


class TestSmackdownBatch6(unittest.TestCase):
    def test_pins_diff_rooms_artifacts_and_cli_audit(self) -> None:
        m1 = [{"memory_id": "m1", "room_id": "main-ring", "pinned": True}]
        m2 = [
            {"memory_id": "m1", "room_id": "main-ring", "pinned": True},
            {"memory_id": "m2", "room_id": "main-ring", "pinned": True},
        ]
        pins = select_effective_pins(m2, room_id="main-ring", limit=1)
        self.assertEqual(len(pins), 1)
        self.assertEqual(pins[0]["memory_id"], "m2")

        diff = diff_memory_lists(m1, m2)
        self.assertEqual(diff["added_count"], 1)

        rooms = discover_rooms([], m2, [])
        self.assertTrue(any(r["room_id"] == "main-ring" for r in rooms))

        art_sum = summarize_artifacts({"a1": {"size_bytes": 120, "uploaded_by": "SYS-A"}})
        self.assertEqual(art_sum["total_bytes"], 120)

        with tempfile.TemporaryDirectory() as tmp:
            alog = Path(tmp) / "cli_audit.jsonl"
            append_cli_audit(alog, "status", "http://127.0.0.1:8000", "ok")
            self.assertTrue(alog.exists())


if __name__ == "__main__":
    unittest.main()
