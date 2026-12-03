import unittest


from ring_core.artifact_lookup import find_artifacts_by_filename
from ring_core.memory_excerpts import format_memory_bullets
from ring_core.session_resume import build_resume_packet
from ring_core.state_diff import summarize_state_delta
from ring_core.time_window import within_iso_window


class TestSmackdownBatch14(unittest.TestCase):
    def test_bullets_resume_delta_artifacts_and_time_window(self) -> None:
        mems = [{"memory_id": "m1", "kind": "rule", "summary": "Keep state", "pinned": True}]
        bullets = format_memory_bullets(mems)
        self.assertIn("[PIN]", bullets[0])

        pkt = build_resume_packet("main-ring", "s1", mems, [])
        self.assertEqual(pkt["room_id"], "main-ring")

        delta = summarize_state_delta({"memories": mems}, {"memories": mems + [{"memory_id": "m2"}]})
        self.assertEqual(delta["memories"], 1)

        arts = {"a1": {"filename": "ring_bundle.zip", "size_bytes": 10}}
        self.assertEqual(len(find_artifacts_by_filename(arts, "bundle")), 1)

        self.assertTrue(within_iso_window("2026-12-03T12:00:00Z", start_iso="2026-12-03T00:00:00Z"))
        self.assertFalse(within_iso_window("2026-12-01T12:00:00Z", start_iso="2026-12-03T00:00:00Z"))


if __name__ == "__main__":
    unittest.main()
