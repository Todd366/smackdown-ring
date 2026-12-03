def recent_memories_by_author(
    memories: list[dict],
    author_id: str,
    room_id: str | None = None,
    limit: int = 10,
) -> list[dict]:
    safe_limit = max(1, int(limit))
    wanted_author = (author_id or "").strip()
    if not wanted_author:
        return []
    matched = [
        dict(m) for m in memories
        if not m.get("superseded_by_id")
        and str(m.get("author_id") or "").strip() == wanted_author
        and (room_id is None or m.get("room_id") == room_id)
    ]
    return matched[-safe_limit:]


def memories_by_author(
    memories: list[dict],
    author_id: str,
    room_id: str | None = None,
    limit: int = 10,
) -> list[dict]:
    return recent_memories_by_author(memories, author_id, room_id=room_id, limit=limit)
