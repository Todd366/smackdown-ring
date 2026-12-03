# Smackdown Ring Troubleshooting

- If `ring_state.json` fails checksum or JSON checks, `RingStore` falls back to rolling backups or replays `ring_journal.jsonl`.
- Run `python ops/journal_seq_check.py` and `python ops/replay_check.py` to inspect event log health.
- Run `bash ops/verify_ring.sh` to re-verify syntax and all unit tests.
