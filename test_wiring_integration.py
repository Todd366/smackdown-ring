import unittest

import app
import relay_cli


class TestSmackdownWiringIntegration(unittest.TestCase):
    def test_app_overview_and_handoff_wiring(self) -> None:
        state = {
            "participants": {"SYS-A": {"name": "Alpha", "mode": "local"}},
            "projects": {"p1": {"title": "BSTM", "room_id": "main-ring"}},
            "artifacts": {},
            "messages": [{"room_id": "main-ring", "content": "Boot OK"}],
            "memories": [
                {"memory_id": "m1", "kind": "rule", "room_id": "main-ring", "pinned": True, "summary": "Zero API keys"},
                {"memory_id": "m2", "kind": "decision", "room_id": "main-ring", "summary": "Atomic JSONL + SHA-256"},
            ],
        }
        ov = app.build_ring_overview(state, room_id="main-ring", limit=5)
        self.assertEqual(ov["room_id"], "main-ring")
        self.assertEqual(len(ov["pinned"]), 1)
        self.assertEqual(len(ov["rules"]), 1)
        self.assertEqual(len(ov["decisions"]), 1)

        handoff = app.compose_room_handoff(state, "main-ring", "SYS-A", "SYS-B", "Continue wiring")
        self.assertEqual(handoff["card"]["to_agent"], "SYS-B")
        self.assertIn("SYS-B", handoff["markdown"])

    def test_relay_cli_dispatch_wiring(self) -> None:
        res = relay_cli.prepare_relay_dispatch(
            room_id="main-ring",
            source_id="SYS-A",
            targets=["SYS-B", "UNKNOWN"],
            content="Sync state across local ring",
            participants={"SYS-B": {"name": "Beta", "mode": "local"}},
            known_ids={"SYS-A", "SYS-B"},
        )
        self.assertTrue(res["ok"])
        self.assertEqual(res["batch"]["targets"], ["SYS-B"])
        self.assertEqual(res["invalid_targets"], ["UNKNOWN"])
        self.assertEqual(res["resolved_targets"], ["Beta"])


if __name__ == "__main__":
    unittest.main()
