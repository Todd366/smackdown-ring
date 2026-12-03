# Smackdown Ring Resilience Notes

- Designed to run locally on lightweight hardware or Termux without cloud key dependencies.
- Combines append-only event journaling (`ring_journal.jsonl`), atomic state writes, SHA-256 checksums, and rolling snapshots.
- Supports memory supersession, compaction checkpoints, session handoff packs, and full journal replay.
