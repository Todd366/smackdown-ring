# Smackdown Ring Persistence Guarantees

- Every state mutation records an append-only event in `ring_journal.jsonl`.
- State snapshots are written atomically to `ring_state.json` with SHA-256 verification and rolling backups.
- Full journal replay and backup fallback ensure deterministic recovery across restarts and sessions.
