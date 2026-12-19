import json
from http.server import ThreadingHTTPServer
from pathlib import Path
import tempfile
from threading import Thread
import unittest
from urllib.request import Request, urlopen
from urllib.error import HTTPError

import app
from ring_core.models import MemoryEntryCreate
from ring_core.store import RingStore


class TestMemoryMutationRoutes(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.original_store = app.STORE
        self.original_token = app.ADMIN_TOKEN
        self.original_require_keys = app.REQUIRE_PARTICIPANT_KEYS
        app.STORE = RingStore(base_dir=Path(self.tmp.name))
        app.ADMIN_TOKEN = "test-ring-admin-token"
        app.REQUIRE_PARTICIPANT_KEYS = False
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), app.RingHandler)
        self.thread = Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base = f"http://127.0.0.1:{self.server.server_port}"

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)
        app.STORE = self.original_store
        app.ADMIN_TOKEN = self.original_token
        app.REQUIRE_PARTICIPANT_KEYS = self.original_require_keys
        self.tmp.cleanup()

    def request(self, method, path, payload=None, admin_token=None, participant_key=None):
        data = None if payload is None else json.dumps(payload).encode()
        req = Request(
            self.base + path,
            data=data,
            method=method,
            headers={"Content-Type": "application/json", **({"X-Ring-Admin-Token": admin_token} if admin_token else {}), **({"X-Ring-Participant-Key": participant_key} if participant_key else {})},
        )
        try:
            with urlopen(req, timeout=3) as response:
                return response.status, json.loads(response.read().decode())
        except HTTPError as exc:
            try:
                payload = json.loads(exc.read().decode())
            finally:
                exc.close()
            return exc.code, payload

    def test_supersede_is_post_and_get_is_not_mutating(self):
        old = app.STORE.commit_memory(
            MemoryEntryCreate(author_id="SYS-A", summary="Original policy", kind="rule")
        )
        status, payload = self.request("POST", "/memory/supersede", {
            "old_memory_id": old["memory_id"],
            "author_id": "SYS-A",
            "new_summary": "Updated policy",
            "kind": "rule",
        })
        self.assertEqual(status, 200)
        self.assertEqual(payload["summary"], "Updated policy")
        self.assertTrue(app.STORE.memories[0].get("superseded_by_id"))

        status, payload = self.request("GET", "/memory/supersede")
        self.assertEqual(status, 404)
        self.assertEqual(payload["error"]["code"], "not_found")

    def test_compact_and_rebuild_are_post_routes(self):
        status, payload = self.request("POST", "/memory/compact", {
            "author_id": "SYS-A",
            "room_id": "main-ring",
            "pin_checkpoint": True,
        })
        self.assertEqual(status, 200)
        self.assertIsInstance(payload, dict)

        status, payload = self.request("POST", "/memory/rebuild", {}, admin_token="test-ring-admin-token")
        self.assertEqual(status, 200)
        self.assertIsInstance(payload, dict)


    def test_participant_credentials_bind_authorship_and_revoke_on_suspension(self):
        from ring_core.models import ParticipantApprovalRequest, ParticipantRegisterRequest

        app.STORE.register_participant(
            ParticipantRegisterRequest(participant_id="SYS-AUTH", platform_name="Auth Test")
        )
        approved = app.STORE.approve_participant(
            "SYS-AUTH", ParticipantApprovalRequest(approve=True)
        )
        key = approved["api_key"]
        self.assertTrue(key.startswith("srk_"))
        self.assertNotIn("api_key_hash", approved)
        self.assertNotIn("api_key_hash", app.STORE.list_participants()[0])
        self.assertEqual(app.STORE.authenticate_participant(key)["participant_id"], "SYS-AUTH")

        app.REQUIRE_PARTICIPANT_KEYS = True
        status, payload = self.request("POST", "/ring/messages", {
            "author_id": "SYS-AUTH", "content": "missing credential"
        })
        self.assertEqual(status, 401)
        self.assertEqual(payload["error"]["code"], "participant_auth_required")

        status, payload = self.request("POST", "/ring/messages", {
            "author_id": "SYS-IMPOSTOR", "content": "spoof attempt"
        }, participant_key=key)
        self.assertEqual(status, 403)
        self.assertEqual(payload["error"]["code"], "author_mismatch")

        status, payload = self.request("POST", "/ring/messages", {
            "author_id": "SYS-AUTH", "content": "authenticated message"
        }, participant_key=key)
        self.assertEqual(status, 200)
        self.assertEqual(payload["author_id"], "SYS-AUTH")

        status, payload = self.request("GET", "/auth/whoami", participant_key=key)
        self.assertEqual(status, 200)
        self.assertEqual(payload["participant_id"], "SYS-AUTH")

        app.STORE.approve_participant(
            "SYS-AUTH", ParticipantApprovalRequest(approve=False)
        )
        self.assertIsNone(app.STORE.authenticate_participant(key))
        status, payload = self.request("GET", "/auth/whoami", participant_key=key)
        self.assertEqual(status, 401)

    def test_rebuild_rejects_missing_invalid_and_unset_admin_tokens(self):
        configured_token = app.ADMIN_TOKEN
        try:
            for token in (None, "incorrect-token"):
                with self.subTest(token=token):
                    status, payload = self.request("POST", "/memory/rebuild", {}, admin_token=token)
                    self.assertEqual(status, 403)
                    self.assertEqual(payload["error"]["code"], "forbidden")

            app.ADMIN_TOKEN = ""
            status, payload = self.request(
                "POST", "/memory/rebuild", {}, admin_token="test-ring-admin-token"
            )
            self.assertEqual(status, 403)
            self.assertEqual(payload["error"]["code"], "forbidden")
        finally:
            app.ADMIN_TOKEN = configured_token


if __name__ == "__main__":
    unittest.main()
