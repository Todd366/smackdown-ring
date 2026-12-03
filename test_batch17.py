import unittest


from ring_core.cli_formatter import format_cli_output
from ring_core.memory_recent_by_author import memories_by_author
from ring_core.relay_summary import summarize_relay_bundle
from ring_core.room_stats_multi import multi_room_stats
from ring_core.state_keys_check import inspect_state_structure


class TestSmackdownBatch17(unittest.TestCase):
    def test_author_mems_relay_summary_state_keys_multi_room_and_cli_fmt(self) -> None:
        mems = [{"memory_id": "m1", "author_id": "SYS-A", "room_id": "main-ring", "pinned": True}]
        self.assertEqual(len(memories_by_author(mems, "SYS-A")), 1)

        rel = summarize_relay_bundle({"ring_message_id": "msg1", "room_id": "main-ring", "packets": [{"target_participant_id": "SYS-B"}]})
        self.assertEqual(rel["packet_count"], 1)

        info = inspect_state_structure({"participants": {}, "projects": {}, "artifacts": {}, "messages": [], "memories": []})
        self.assertTrue(info["all_expected_present"])

        multi = multi_room_stats(["main-ring"], mems, [])
        self.assertEqual(multi["main-ring"]["pinned_memories"], 1)

        txt = format_cli_output({"ok": True}, as_json=False)
        self.assertIn("ok: True", txt)


if __name__ == "__main__":
    unittest.main()
