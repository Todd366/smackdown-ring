from pathlib import Path
import tempfile
import unittest


from ring_core.context_budget import fit_memories_to_char_budget
from ring_core.health_summary import build_system_health_card
from ring_core.memory_resolver import resolve_memory_conflicts
from ring_core.participant_matrix import build_relay_matrix
from ring_core.snapshot_verify import verify_snapshot_file


class TestSmackdownBatch8(unittest.TestCase):
    def test_resolver_budget_snapshot_matrix_and_health_card(self) -> None:
        mems = [
            {"memory_id": "m1", "room_id": "main-ring", "kind": "rule", "summary": "Rule 1", "pinned": True},
            {"memory_id": "m2", "room_id": "main-ring", "kind": "rule", "summary": "Rule 2", "pinned": True},
            {"memory_id": "m3", "room_id": "main-ring", "kind": "fact", "summary": "Detail", "pinned": False},
        ]
        res = resolve_memory_conflicts(mems)
        self.assertTrue(res["has_multi_pinned_warnings"])

        fitted = fit_memories_to_char_budget(mems, max_chars=200)
        self.assertGreaterEqual(len(fitted), 1)

        edges = build_relay_matrix(["SYS-A", "SYS-B", "SYS-A"])
        self.assertEqual(len(edges), 2)

        card = build_system_health_card(2, 1, 1, 5, 3, True, True)
        self.assertEqual(card["status"], "healthy")

        with tempfile.TemporaryDirectory() as tmp:
            sf = Path(tmp) / "snap.json"
            sf.write_text('{"memories":[]}', encoding="utf-8")
            info = verify_snapshot_file(sf)
            self.assertTrue(info["valid_json"])
            self.assertEqual(len(info["sha256"]), 64)


if __name__ == "__main__":
    unittest.main()
