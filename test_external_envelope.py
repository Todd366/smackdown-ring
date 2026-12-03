"""Tests for the Smackdown Ring external agent envelope contract."""

import unittest

from ring_core.external_envelope import (
    build_external_agent_envelope,
    validate_external_agent_envelope,
)


class TestExternalEnvelope(unittest.TestCase):
    def test_valid_envelope(self) -> None:
        env = build_external_agent_envelope(
            room_id="main-ring",
            from_agent="smackdown-ring",
            to_agent="meta-ai",
            message="Sync room state and boundaries",
            overview={"pinned": [{"id": "p1"}], "recent": [{"id": "r1"}]},
            handoff={"markdown": "# Handoff"},
        )
        self.assertTrue(env["validation"]["ok"])
        self.assertEqual(env["context"]["pinned_count"], 1)
        self.assertEqual(env["context"]["recent_count"], 1)

    def test_missing_policy_ack_fails_validation(self) -> None:
        res = validate_external_agent_envelope({
            "room_id": "main-ring",
            "from_agent": "meta-ai",
            "to_agent": "smackdown-ring",
            "policy_ack": "",
            "message": "Hello",
        })
        self.assertFalse(res["ok"])
        self.assertIn("policy_ack", res["missing"])


if __name__ == "__main__":
    unittest.main()
