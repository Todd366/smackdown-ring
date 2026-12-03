import unittest


from ring_core.artifact_lookup_by_id import get_artifact_record
from ring_core.dict_merge import merge_flat_dicts
from ring_core.journal_event_filter import filter_journal_events
from ring_core.memory_recent_rules import recent_rules
from ring_core.relay_payload_check import validate_relay_payload


class TestSmackdownBatch23(unittest.TestCase):
    def test_rules_relay_check_journal_filter_artifact_lookup_and_merge(self) -> None:
        mems = [{"memory_id": "m1", "kind": "rule", "room_id": "main-ring", "summary": "Stay local"}]
        rules = recent_rules(mems, room_id="main-ring", limit=5)
        self.assertEqual(len(rules), 1)

        ok, reason = validate_relay_payload({"content": "Hello"})
        self.assertTrue(ok)
        self.assertEqual(reason, "ok")

        evts = filter_journal_events([{"event_type": "a"}, {"event_type": "b"}], event_type="a")
        self.assertEqual(len(evts), 1)

        art = get_artifact_record({"a1": {"filename": "x.txt"}}, "a1")
        self.assertEqual(art["filename"], "x.txt")

        merged = merge_flat_dicts({"a": 1, "b": 2}, {"b": 9, "c": None})
        self.assertEqual(merged, {"a": 1, "b": 9})


if __name__ == "__main__":
    unittest.main()
