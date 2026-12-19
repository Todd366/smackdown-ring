# Smackdown Ring Security Hardening — v3 Foundation

## Implemented in this release

- Default listener is local-only (`127.0.0.1`) in both the application entry point and `RingConfig`.
- Administrative authorization fails closed: if `RING_ADMIN_TOKEN` is unset, approval and rebuild operations are denied.
- Project file listings no longer disclose absolute workspace paths.
- Dashboard participant and message rendering uses DOM nodes and `textContent`; untrusted values are not interpolated into `innerHTML` or inline event-handler strings.
- Responses include `nosniff`, frame denial, a restrictive content security policy, and a no-referrer policy.
- Data-list, memory, relay, project, and artifact reads require an active participant credential and a role permission.
- Cross-origin browser access is disabled by default and uses an exact `RING_ALLOWED_ORIGINS` allowlist.
- Supabase persistence keeps snapshots, the append-only journal, authorization grants, and artifact bytes outside the application process.

## Configure administration

Generate a high-entropy token and set it in the environment before starting the service. Example (Termux):

```bash
export RING_ADMIN_TOKEN="replace-with-a-long-random-secret"
export RING_HOST="127.0.0.1"
bash ops/start_ring.sh
```

Send the token in the `X-Ring-Admin-Token` request header for administrative operations. Keep it private.

## Remaining security boundary

This is not a complete multi-tenant identity system. Approved participants with read permissions can currently access shared data across rooms; room/project membership isolation is not implemented. Participant registration is open, but activation requires the administrator token. TLS must be terminated by the hosting platform or a trusted proxy. Do not assign participant credentials to untrusted users.

## Next implementation gate

Add explicit room/project membership and privacy boundaries before inviting users who should not share all ring data. Add tests for cross-room access, project ownership, and authorization revocation before treating the service as multi-tenant secure.
