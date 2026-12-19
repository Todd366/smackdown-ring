import tempfile
import unittest
from pathlib import Path

from ring_core.models import (
    MemoryEntryCreate,
    MemoryKind,
    ParticipantApprovalRequest,
    ParticipantRegisterRequest,
    ParticipantStatus,
    ProjectCreate,
    RingMessageCreate,
    ValidationError,
)
from ring_core.store import RingStore


class TestSmackdownRingPersistence(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.store = RingStore(base_dir=Path(self._tmp.name))

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_memory_survives_reload_and_injects_into_relay(self) -> None:
        self.store.register_participant(
            ParticipantRegisterRequest(participant_id="SYS-ALPHA", platform_name="AlphaAI")
        )
        approved = self.store.approve_participant(
            "SYS-ALPHA", ParticipantApprovalRequest(approve=True)
        )
        self.assertIsNotNone(approved)
        self.assertEqual(approved["status"], ParticipantStatus.ACTIVE.value)

        mem = self.store.commit_memory(
            MemoryEntryCreate(
                author_id="SYS-ALPHA",
                summary="Use ThreadingHTTPServer in Termux to avoid Rust/Maturin builds.",
                kind=MemoryKind.DECISION,
                room_id="main-ring",
                tags=["termux", "architecture"],
                pinned=True,
            )
        )
        self.assertTrue(mem["memory_id"].startswith("mem-"))
        self.assertTrue(self.store.journal_file.exists())
        self.assertTrue(self.store.checksum_file.exists())

        msg = self.store.post_message(
            RingMessageCreate(
                author_id="SYS-ALPHA",
                content="Ready for multi-system review.",
                room_id="main-ring",
            )
        )
        packet = self.store.build_relay_packet(msg["message_id"], "SYS-BETA")
        self.assertIsNotNone(packet)
        self.assertIn("[PERSISTENT CONTEXT]", packet.payload_text)
        self.assertIn("ThreadingHTTPServer", packet.payload_text)

        # Reload store from disk and verify memory + bootstrap survive restart
        reloaded = RingStore(base_dir=Path(self._tmp.name))
        self.assertEqual(len(reloaded.memories), 1)
        boot = reloaded.build_memory_bootstrap(room_id="main-ring", target_participant_id="SYS-BETA")
        self.assertIn("ThreadingHTTPServer", boot["bootstrap_text"])


    def test_participant_key_is_hashed_persisted_and_rotated(self) -> None:
        self.store.register_participant(
            ParticipantRegisterRequest(participant_id="SYS-KEY", platform_name="Key Test")
        )
        approved = self.store.approve_participant(
            "SYS-KEY", ParticipantApprovalRequest(approve=True)
        )
        first_key = approved["api_key"]
        stored = self.store.participants["SYS-KEY"]
        self.assertNotEqual(stored["api_key_hash"], first_key)
        self.assertNotIn("api_key", stored)
        self.assertEqual(self.store.authenticate_participant(first_key)["participant_id"], "SYS-KEY")

        reloaded = RingStore(base_dir=Path(self._tmp.name))
        self.assertEqual(reloaded.authenticate_participant(first_key)["participant_id"], "SYS-KEY")
        suspended = reloaded.approve_participant(
            "SYS-KEY", ParticipantApprovalRequest(approve=False)
        )
        self.assertEqual(suspended["status"], ParticipantStatus.SUSPENDED.value)
        self.assertIsNone(reloaded.authenticate_participant(first_key))

        with self.assertRaises(ValidationError):
            reloaded.register_participant(
                ParticipantRegisterRequest(participant_id="SYS-KEY", platform_name="Takeover")
            )

    def test_corrupt_state_recovers_from_backup(self) -> None:
        self.store.register_participant(
            ParticipantRegisterRequest(participant_id="SYS-ONE", platform_name="One")
        )
        self.store.commit_memory(
            MemoryEntryCreate(
                author_id="SYS-ONE",
                summary="Durable checkpoint before corruption test.",
                kind=MemoryKind.CHECKPOINT,
                pinned=True,
            )
        )
        # Corrupt active ring_state.json
        self.store.state_file.write_text("{corrupt json", encoding="utf-8")

        recovered = RingStore(base_dir=Path(self._tmp.name))
        self.assertEqual(len(recovered.memories), 1)
        self.assertEqual(
            recovered.memories[0]["summary"], "Durable checkpoint before corruption test."
        )

    def test_rejects_invalid_identifier_and_unknown_artifact(self) -> None:
        with self.assertRaises(ValidationError):
            ParticipantRegisterRequest(participant_id="../evil", platform_name="Bad")
        with self.assertRaises(ValidationError):
            self.store.post_message(
                RingMessageCreate(
                    author_id="SYS-ONE",
                    content="Missing artifact",
                    artifact_ids=["art-nonexistent"],
                )
            )


if __name__ == "__main__":
    unittest.main()


class TestSmackdownRingLifecycle(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.store = RingStore(base_dir=Path(self._tmp.name))

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_supersede_and_compact_and_verify_journal(self) -> None:
        m1 = self.store.commit_memory(
            MemoryEntryCreate(
                author_id="SYS-1",
                summary="Use port 9000 for Smackdown Ring.",
                kind=MemoryKind.DECISION,
                pinned=True,
            )
        )
        m2 = self.store.supersede_memory(
            old_memory_id=m1["memory_id"],
            author_id="SYS-1",
            new_summary="Standardize Smackdown Ring on port 8000.",
            pinned=True,
        )
        self.assertIsNotNone(m2)
        self.assertEqual(m2["supersedes_id"], m1["memory_id"])
        self.assertFalse(self.store.memories[0]["pinned"])

        self.store.commit_memory(
            MemoryEntryCreate(
                author_id="SYS-1",
                summary="Observed clean relay packet roundtrip.",
                kind=MemoryKind.FACT,
                pinned=False,
            )
        )
        comp = self.store.compact_memories(author_id="SYS-1", room_id="main-ring")
        self.assertEqual(comp["compacted_count"], 1)
        self.assertIsNotNone(comp["checkpoint"])

        jstatus = self.store.verify_journal()
        self.assertTrue(jstatus["healthy"])
        self.assertGreaterEqual(jstatus["valid_events"], 4)

    def test_rebuild_from_journal_restores_state(self) -> None:
        self.store.register_participant(
            ParticipantRegisterRequest(participant_id="SYS-REPLAY", platform_name="ReplayAI")
        )
        self.store.commit_memory(
            MemoryEntryCreate(
                author_id="SYS-REPLAY",
                summary="Journal replay anchor.",
                kind=MemoryKind.RULE,
                pinned=True,
            )
        )
        # Remove snapshot and backups to force pure journal replay
        if self.store.state_file.exists():
            self.store.state_file.unlink()
        for snap in self.store.backups_dir.glob("ring_state_*.json"):
            snap.unlink()

        res = self.store.rebuild_from_journal()
        self.assertTrue(res["restored"])
        self.assertEqual(len(self.store.memories), 1)
        self.assertIn("SYS-REPLAY", self.store.participants)
