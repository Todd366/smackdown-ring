import copy
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from ring_core.authorization import AuthorizationStore
from ring_core.models import ParticipantRegisterRequest, ProjectCreate
from ring_core.store import RingStore
from ring_core.supabase_persistence import SupabasePersistence


class MemoryPersistence:
    def __init__(self):
        self.snapshot = None
        self.journal = []
        self.authorization = None
        self.artifacts = {}

    def load_snapshot(self):
        return copy.deepcopy(self.snapshot)

    def save_snapshot(self, snapshot_text, checksum):
        self.snapshot = {"snapshot_text": snapshot_text, "checksum": checksum}

    def load_journal(self):
        return copy.deepcopy(self.journal)

    def append_journal(self, record):
        self.journal.append(copy.deepcopy(record))

    def load_authorization(self):
        return copy.deepcopy(self.authorization)

    def save_authorization(self, payload):
        self.authorization = copy.deepcopy(payload)

    def upload_artifact(self, storage_key, content, content_type):
        self.artifacts[storage_key] = (content, content_type)

    def download_artifact(self, storage_key):
        return self.artifacts[storage_key][0]


class TestSupabaseBackedState(unittest.TestCase):
    def test_existing_local_artifact_migrates_to_supabase_storage(self):
        persistence = MemoryPersistence()
        with tempfile.TemporaryDirectory() as temp_dir:
            data_dir = Path(temp_dir)
            local = RingStore(base_dir=data_dir)
            artifact = local.save_artifact(
                filename="legacy.txt",
                content=b"legacy artifact",
                content_type="text/plain",
                uploaded_by="SYS-LOCAL",
            )

            migrated = RingStore(base_dir=data_dir, persistence=persistence)

        stored = migrated.artifacts[artifact["artifact_id"]]
        self.assertTrue(stored["storage_key"].startswith("artifacts/"))
        self.assertEqual(persistence.artifacts[stored["storage_key"]][0], b"legacy artifact")

    def test_journal_rebuilds_state_when_remote_snapshot_is_missing(self):
        persistence = MemoryPersistence()
        persistence.journal = [
            {
                "event_id": "evt-existing",
                "event_type": "participant_registered",
                "recorded_at": "2026-12-19T00:00:00+00:00",
                "payload": {"participant_id": "SYS-RESTORED", "status": "pending_approval"},
            }
        ]
        with tempfile.TemporaryDirectory() as temp_dir:
            restored = RingStore(base_dir=Path(temp_dir), persistence=persistence)

        self.assertIn("SYS-RESTORED", restored.participants)
        self.assertIsNotNone(persistence.snapshot)

    def test_journal_replays_events_newer_than_remote_snapshot(self):
        persistence = MemoryPersistence()
        with tempfile.TemporaryDirectory() as first_dir, tempfile.TemporaryDirectory() as second_dir:
            first = RingStore(base_dir=Path(first_dir), persistence=persistence)
            first.register_participant(
                ParticipantRegisterRequest(participant_id="SYS-INITIAL", platform_name="Initial")
            )
            persistence.append_journal(
                {
                    "event_id": "evt-after-snapshot",
                    "event_type": "participant_registered",
                    "recorded_at": "2026-12-19T00:00:00+00:00",
                    "payload": {
                        "participant_id": "SYS-RECOVERED",
                        "status": "pending_approval",
                    },
                }
            )

            restored = RingStore(base_dir=Path(second_dir), persistence=persistence)

        self.assertIn("SYS-INITIAL", restored.participants)
        self.assertIn("SYS-RECOVERED", restored.participants)
        self.assertEqual(restored.last_event_id, "evt-after-snapshot")

    def test_snapshot_and_journal_reload_from_remote_store(self):
        persistence = MemoryPersistence()
        with tempfile.TemporaryDirectory() as first_dir, tempfile.TemporaryDirectory() as second_dir:
            first = RingStore(base_dir=Path(first_dir), persistence=persistence)
            first.register_participant(
                ParticipantRegisterRequest(participant_id="SYS-REMOTE", platform_name="Remote")
            )

            restored = RingStore(base_dir=Path(second_dir), persistence=persistence)

        self.assertIn("SYS-REMOTE", restored.participants)
        self.assertEqual(len(persistence.journal), 1)
        self.assertEqual(
            hashlib.sha256(persistence.snapshot["snapshot_text"].encode("utf-8")).hexdigest(),
            persistence.snapshot["checksum"],
        )

    def test_artifacts_are_restored_from_remote_storage_when_local_cache_is_empty(self):
        persistence = MemoryPersistence()
        with tempfile.TemporaryDirectory() as first_dir, tempfile.TemporaryDirectory() as second_dir:
            first = RingStore(base_dir=Path(first_dir), persistence=persistence)
            project = first.create_project(ProjectCreate(title="Workspace", owner_id="SYS-REMOTE"))
            artifact = first.save_artifact(
                filename="notes.txt",
                content=b"durable artifact",
                content_type="text/plain",
                uploaded_by="SYS-REMOTE",
                project_id=project["project_id"],
            )

            restored = RingStore(base_dir=Path(second_dir), persistence=persistence)
            restored.materialize_project_artifacts(project["project_id"])
            artifact_path = Path(
                restored.artifacts[artifact["artifact_id"]]["stored_path"]
            )
            restored_bytes = artifact_path.read_bytes()

        self.assertEqual(restored_bytes, b"durable artifact")

    def test_authorization_grants_reload_from_remote_store(self):
        persistence = MemoryPersistence()
        with tempfile.TemporaryDirectory() as temp_dir:
            first = AuthorizationStore(Path(temp_dir) / "authorization.json", persistence)
            first.bootstrap_founder("SYS-FOUNDER")
            restored = AuthorizationStore(Path(temp_dir) / "other.json", persistence)

        self.assertEqual(restored.role_for("SYS-FOUNDER"), "founder")

    def test_partial_supabase_configuration_fails_closed(self):
        with patch.dict(
            "os.environ",
            {"SUPABASE_URL": "https://example.supabase.co"},
            clear=True,
        ):
            with self.assertRaisesRegex(RuntimeError, "Both SUPABASE_URL"):
                SupabasePersistence.from_env()

    def test_snapshot_load_uses_supabase_rest_api(self):
        class Response:
            def __enter__(self):
                return self

            def __exit__(self, *_args):
                return None

            def read(self):
                return json.dumps([{"snapshot_text": "{}", "checksum": "digest"}]).encode()

        persistence = SupabasePersistence("https://example.supabase.co", "service-secret")
        with patch("ring_core.supabase_persistence.urlopen", return_value=Response()) as open_url:
            result = persistence.load_snapshot()

        self.assertEqual(result["checksum"], "digest")
        request = open_url.call_args.args[0]
        self.assertIn("/rest/v1/ring_runtime_state?", request.full_url)
        self.assertEqual(request.get_method(), "GET")

    def test_remote_url_must_use_https(self):
        with self.assertRaisesRegex(ValueError, "HTTPS project origin"):
            SupabasePersistence("http://example.supabase.co", "service-secret")


if __name__ == "__main__":
    unittest.main()
