import time
import unittest


from ring_core.memory_search_advanced import query_memories_filtered
from ring_core.project_summary import build_project_overview
from ring_core.relay_envelope import wrap_external_relay_text
from ring_core.state_compact import prune_superseded_history
from ring_core.uptime_tracker import UptimeTracker


class TestSmackdownBatch9(unittest.TestCase):
    def test_search_compact_envelope_projects_and_uptime(self) -> None:
        mems = [
            {"memory_id": "m1", "author_id": "SYS-A", "kind": "rule", "room_id": "main-ring", "superseded_by_id": "m2"},
            {"memory_id": "m2", "author_id": "SYS-A", "kind": "rule", "room_id": "main-ring"},
        ]
        active = query_memories_filtered(mems, author_id="SYS-A", kind="rule")
        self.assertEqual(len(active), 1)
        self.assertEqual(active[0]["memory_id"], "m2")

        pruned = prune_superseded_history(mems, keep_superseded=False)
        self.assertEqual(len(pruned), 1)

        env = wrap_external_relay_text("SYS-A", "SYS-B", "main-ring", "Check schema")
        self.assertIn("UNTRUSTED EXTERNAL INPUT", env)

        projs = {"p1": {"title": "Ring", "owner_id": "SYS-A", "workspace_path": "/tmp/ws"}}
        arts = {"a1": {"project_id": "p1"}}
        overview = build_project_overview(projs, arts)
        self.assertEqual(overview[0]["artifact_count"], 1)

        up = UptimeTracker()
        time.sleep(0.01)
        self.assertGreaterEqual(up.elapsed_seconds(), 0.0)


if __name__ == "__main__":
    unittest.main()
