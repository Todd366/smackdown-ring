# Smackdown Ring Security Hardening — v3 Foundation

## Implemented in this release

- Default listener is local-only (`127.0.0.1`) in both the application entry point and `RingConfig`.
- Administrative authorization fails closed: if `RING_ADMIN_TOKEN` is unset, approval and rebuild operations are denied.
- Project file listings no longer disclose absolute workspace paths.
- Dashboard participant and message rendering uses DOM nodes and `textContent`; untrusted values are not interpolated into `innerHTML` or inline event-handler strings.
- Responses include `nosniff`, frame denial, a restrictive content security policy, and a no-referrer policy.
- Existing persistent store formats and identifiers are retained; this release does not rewrite user data.

## Configure administration

Generate a high-entropy token and set it in the environment before starting the service. Example (Termux):

```bash
export RING_ADMIN_TOKEN="replace-with-a-long-random-secret"
export RING_HOST="127.0.0.1"
bash ops/start_ring.sh
```

Send the token in the `X-Ring-Admin-Token` request header for administrative operations. Keep it private.

## Remaining security boundary

This is a security foundation, not a complete multi-user identity and authorization system. Participant IDs and authorship fields are still supplied by clients; ordinary read, message, memory, project, and artifact endpoints do not yet enforce authenticated principals or room/project membership. The admin token protects selected administrative operations only. Keep the service on loopback or behind a trusted access-controlled network boundary.

## Next implementation gate

Add credential-backed participant principals, authenticated sessions, room/project membership, server-derived authorship, and deny-by-default access policies. Preserve existing participant IDs and stored data during migration. Add tests for impersonation, cross-room access, project ownership, artifact downloads, and session revocation before treating the service as multi-user secure.
