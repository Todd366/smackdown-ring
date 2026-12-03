# Smackdown Ring Architecture Overview

- **Core Persistence (`ring_core/store.py`)**: Thread-safe `RingStore` backed by `ring_journal.jsonl`, atomic `ring_state.json` snapshots with SHA-256 verification, and rolling backups.
- **Durable Memory Vault**: Supports typed entries (`fact`, `decision`, `rule`, `checkpoint`, `challenge_outcome`), pinning, supersession chains, compaction, and room/thread digests.
- **Zero External Key Dependency**: Runs locally in Python with standard tooling and Termux compatibility.
