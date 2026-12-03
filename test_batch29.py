import unittest


from ring_core.artifact_name_list import list_artifact_filenames
from ring_core.journal_tail_events import tail_journal_events
from ring_core.memory_recent_by_room import recent_memories_in_room
from ring_core.relay_participant_count import participant_mode_counts
from ring_core.text_line_count import count_non_empty_lines


class TestSmackdownBatch29(unittest.TestCase):
    def test_room_mems_mode_counts_tail_events_artifact_names_and_lines(self) -> None:
        mems = [{"memory_id": "m1", "room_id": "main-ring", "summary": "Keep local"}]
        self.assertEqual(len(recent_memories_in_room(mems, "main-ring")), 1)

        mc = participant_mode_counts({"A": {"mode": "local"}, "B": {"mode": "local"}})
        self.assertEqual(mc["local"], 2)

        tail = tail_journal_events([{"event_type": "1"}, {"event_type": "2"}], count=1)
        self.assertEqual(len(tail), 1)
        self.assertEqual(tail[0]["event_type"], "2")

        names = list_artifact_filenames({"a1": {"filename": "b.txt"}, "a2": {"filename": "a.txt"}})
        self.assertEqual(names, ["a.txt", "b.txt"])

        self.assertEqual(count_non_empty_lines("line1\n\nline2\n"), 2)


if __name__ == "__main__":
    unittest.main()
