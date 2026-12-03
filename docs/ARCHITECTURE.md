# Smackdown Ring Architecture

## Core Principles
- **Zero External API Keys**: Operates locally over HTTP (`ThreadingHTTPServer`) with manual/browser/CLI relay packets.
- **Multi-Layer Persistence**:
  - `ring_journal.jsonl`: Append-only event log of state mutations.
  - `ring_state.json` + `ring_state.sha256`: Atomic state snapshot with SHA-256 verification.
  - `backups/`: Rolling state snapshots for fast recovery.
- **Durable Memory Vault**: Supports typed entries (`fact`, `decision`, `rule`, `checkpoint`, `challenge_outcome`), pinning, supersession, compaction, and session bootstrap briefings.
