# Smackdown Ring Operations Runbook

## Start & Verify
- Run `bash ops/verify_ring.sh` to compile all modules and run unit tests.
- Run `bash ops/start_ring.sh` to start the persistent hub on port `8000`.

## Recovery & Backups
- Snapshots live in `backups/` and `backups/snapshots/`.
- Journal events live in `ring_journal.jsonl` and can be verified via `/memory/verify`.
