# Smackdown Ring — Authorization Phase 2

The authorization engine is active in the HTTP application. It separates technical administration from institutional authority and evaluates role permissions through one central policy module (`ring_core/authorization.py`).

## Roles

- `founder`: reserved institutional authority; bootstrapped only from `RING_FOUNDER_PARTICIPANT_ID`.
- `institutional_steward`: governance and continuity permissions; assigned only by the authenticated founder.
- `system_admin`: technical operations and participant administration; does not receive founder or stewardship powers.
- `project_manager`: scoped project/room delivery permissions.
- `participant`: ordinary authenticated collaboration.
- `observer`: read-only collaboration.

Unknown identities and roles fail closed. Ordinary participants can write messages and memories but cannot manage projects or artifacts. Role grants can be scoped to `global`, `room`, `project`, or `artifact`. Grant and revoke actions and permission denials are written to `ring_authorization.json`.

## Production activation

Set these server environment variables before starting the service:

```sh
export RING_REQUIRE_PARTICIPANT_KEYS=1
export RING_REQUIRE_ACTIVE_AUTHOR=1
export RING_FOUNDER_PARTICIPANT_ID='THE_APPROVED_FOUNDER_PARTICIPANT_ID'
export RING_ADMIN_TOKEN='A_LONG_RANDOM_ADMIN_SECRET'
```

The participant ID must already be registered and approved, and the founder must use the API key issued at approval. Do not place API keys or admin tokens in source files, ZIP archives, screenshots, or the repository. If the founder ID is not configured, the system deliberately has no founder grant and institutional role assignment is unavailable.

## Endpoints

- `GET /authorization/me` with `X-Ring-Participant-Key`: returns the authenticated participant's effective global role and permissions.
- `GET /authorization/grants` with `X-Ring-Admin-Token`: lists grants for technical inspection; this does not confer institutional authority.
- `POST /authorization/grants` with founder `X-Ring-Participant-Key`: JSON `{ "participant_id":"...", "role":"institutional_steward|system_admin|project_manager|participant|observer", "scope_type":"global|room|project|artifact", "scope_id":"*" }`.
- `POST /authorization/grants/{grant_id}/revoke` with founder `X-Ring-Participant-Key`: revokes an active grant.

Authenticated message writes, memory writes, project creation, and artifact uploads now pass through the central authorization policy. Reads remain compatible with the existing collaboration interface in this release; room/project read filtering is a follow-on hardening gate and must be completed before exposing confidential rooms to untrusted users.

## Migration

Participant-key enforcement defaults to enabled. Approve participants and securely distribute each one-time API key before enabling external clients. Existing participants without keys must be re-approved/rotated. Preserve `ring_authorization.json` with the application state and back it up. Never delete or hand-edit it while the service is running.
