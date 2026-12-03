# Smackdown Ring Memory Schema

Each entry in `memories` includes:
- `memory_id`: Unique identifier (`mem-...`).
- `author_id`: System or participant that committed the memory.
- `kind`: `fact`, `decision`, `rule`, `checkpoint`, or `challenge_outcome`.
- `summary`: Concise durable statement.
- `room_id`, `thread_id`, `project_id`: Scope anchors.
- `tags`, `pinned`: Retrieval and relay injection controls.
- `supersedes_id`, `superseded_by_id`, `compacted_into_id`: Lifecycle lineage links.
