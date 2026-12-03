# Smackdown Ring Persistent Memory Protocol

## Memory Entry Kinds
- `fact`: Verified observation or environment detail.
- `decision`: Agreed architectural or operational choice.
- `rule`: Standing invariant or safety rule across sessions.
- `checkpoint`: Compacted or milestone state summary.
- `challenge_outcome`: Resolution of a multi-system debate or challenge.

## Lifecycle Controls
- **Pinning**: High-priority entries injected into relay packets and session bootstrap briefings.
- **Supersession**: Replaces outdated entries with a newer revision while preserving lineage in the journal.
- **Compaction**: Summarizes unpinned entries into a milestone checkpoint.
