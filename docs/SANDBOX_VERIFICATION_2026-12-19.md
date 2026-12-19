# Sandbox Verification — 2026-12-19

## Changes in this review build

- Corrected the API route test helper to send the admin credential in the header actually required by the application: `X-Ring-Admin-Token`.
- Added regression coverage proving `/memory/rebuild` rejects a missing token, an incorrect token, and any token when the server-side `RING_ADMIN_TOKEN` is unset.
- Explicitly close `HTTPError` response streams in the test helper to avoid leaking response resources during negative-route tests.
- No production admin-authentication code was weakened or changed for this fix.

## Verification performed in an isolated sandbox

- `python -m unittest test_api_routes -v` — 3 tests passed.
- `bash ops/verify_ring.sh` — 44 tests passed; `VERIFY_RING_OK`.
- `python -m compileall -q .` — passed.
- AST parse of all Python files — 332 files passed.
- `python ops/smoke_test.py` — `smoke_ok: true`; persisted memory was reloaded successfully.

## Deployment security boundary

The admin token currently protects selected administrative operations, including participant approval and memory rebuild. Ordinary participant, project, message, memory, artifact, export, and relay endpoints do not yet enforce authenticated participant principals or room/project membership. Client-supplied author IDs are not proof of identity.

Keep the service bound to `127.0.0.1`, or place it behind a trusted access-control boundary. This build is not approved for direct public-internet exposure. A full multi-user identity/session and authorization layer, including impersonation and cross-room access tests, remains a required deployment gate.
