# Smackdown Ring Release Checklist

- Compile every Python module with `python -m compileall -q .`.
- Run `bash ops/verify_ring.sh` and confirm the full test suite exits successfully.
- Run `python ops/smoke_test.py` from the repository root to verify durable memory write/reload.
- Verify `ring_state.json`, `ring_state.sha256`, `ring_journal.jsonl`, and `backups/` integrity before live relay sessions.
- Configure `RING_HOST` deliberately; use `127.0.0.1` for local-only use.
- Set a strong `RING_ADMIN_TOKEN` and restrict network access before exposing the hub to a trusted network. Do not treat the admin token as full multi-user authentication.
- Confirm that operational exports/backups do not contain credentials or sensitive data before sharing them.
