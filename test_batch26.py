import unittest


from ring_core.iso_date_prefix import extract_iso_date
from ring_core.journal_last_event import get_last_journal_event
from ring_core.memory_recent_facts import recent_facts
from ring_core.memory_tag_search import memories_with_tag
from ring_core.relay_target_names import resolve_target_names


class TestSmackdownBatch26(unittest.TestCase):
    def test_facts_target_names_last_event_tag_search_and_iso_date(self) -> None:
        mems = [{"memory_id": "m1", "kind": "fact", "room_id": "main-ring", "tags": ["Core"]}]
        facts = recent_facts(mems, room_id="main-ring", limit=5)
        self.assertEqual(len(facts), 1)

        tagged = memories_with_tag(mems, "core")
        self.assertEqual(len(tagged), 1)

        names = resolve_target_names(["SYS-A", "SYS-B"], {"SYS-A": {"name": "Alpha"}})
        self.assertEqual(names, ["Alpha", "SYS-B"])

        last = get_last_journal_event([{"event_type": "one"}, {"event_type": "two"}])
        self.assertEqual(last["event_type"], "two")

        self.assertEqual(extract_iso_date("2026-12-03T18:00:00Z"), "2026-12-03")
        self.assertIsNone(extract_iso_date("not-a-date"))


if __name__ == "__main__":
    unittest.main()
