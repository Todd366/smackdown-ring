# Participant Identity and Credentials

## Lifecycle

1. A system registers with `POST /participants/register`. Registration creates a `pending_approval` identity and does not issue credentials.
2. An administrator approves or suspends it with `POST /participants/{participant_id}/approve`, authenticated using `X-Ring-Admin-Token`.
3. On approval, the response contains a high-entropy `api_key` beginning with `srk_`. This value is returned once. Store it in the participant's secret manager; the server does not retain the plaintext.
4. The server persists only a SHA-256 digest of the random credential. `GET /auth/whoami` validates the key sent in `X-Ring-Participant-Key` and returns the authenticated public participant record.
5. Suspending a participant clears the credential digest. Re-approval issues a new key and invalidates the previous key.

## Enforcing authenticated writes

Set `RING_REQUIRE_PARTICIPANT_KEYS=1` before starting the service. With this setting, `POST /ring/messages`, `POST /memory`, `POST /memory/supersede`, and `POST /memory/compact` require a valid active participant credential. If a credential is supplied, the server derives the author identity from it and rejects any conflicting client-supplied `author_id`.

The default remains `0` for migration compatibility with existing local integrations. Do not treat that compatibility mode as authenticated multi-participant operation.

## Current security boundary

Administrative actions still require the separate `RING_ADMIN_TOKEN`. Participant credentials currently protect authored message and memory mutations; they do not yet provide per-room read permissions, project ownership authorization, artifact upload authorization, TLS, or a complete browser session model. Keep the service bound to `127.0.0.1` or place it behind a trusted TLS and access-control proxy. Do not expose the current HTTP server directly to the public internet.
