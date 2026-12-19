# Participant Identity and Credentials

## Lifecycle

1. A system registers with `POST /participants/register`. Registration creates a `pending_approval` identity and does not issue credentials.
2. An administrator approves or suspends it with `POST /participants/{participant_id}/approve`, authenticated using `X-Ring-Admin-Token`.
3. On approval, the response contains a high-entropy `api_key` beginning with `srk_`. This value is returned once. Store it in the participant's secret manager; the server does not retain the plaintext.
4. The server persists only a SHA-256 digest of the random credential. `GET /auth/whoami` validates the key sent in `X-Ring-Participant-Key` and returns the authenticated public participant record.
5. Suspending a participant clears the credential digest. Re-approval issues a new key and invalidates the previous key.

## Enforcing authenticated access

`RING_REQUIRE_PARTICIPANT_KEYS=1` is the default and is enabled in the Render deployment profile. Data reads and writes require an active participant credential in `X-Ring-Participant-Key`, then check the corresponding role permission. Authenticated writes derive the author identity from the credential and reject any conflicting client-supplied `author_id`.

Public registration creates only pending identities. Approval still requires the separate `RING_ADMIN_TOKEN`; journal verification also requires this token.

## Current security boundary

Participant roles apply to the shared ring. Room/project membership isolation is not implemented, so any participant with the relevant read permission can access data across rooms. Set `RING_ALLOWED_ORIGINS` to exact trusted UI origins; this is a browser boundary, not a replacement for participant credentials. Render terminates TLS for the hosted service. Do not grant participant keys to untrusted users.
