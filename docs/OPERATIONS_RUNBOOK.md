# Smackdown Ring Operations Runbook

- **Startup & Verification**: Run `bash ops/verify_ring.sh` before starting the server (`bash ops/start_ring.sh`).
- **Inspect State & Memory**: Use `ops/state_counts.py`, `ops/rules_list.py`, `ops/decisions_list.py`, and `ops/recent_pins.py`.
- **Recovery & Hygiene**: Monitor `ring_journal.jsonl` with `ops/journal_metrics.py` and verify snapshots with `ops/verify_latest_backup.py`.
