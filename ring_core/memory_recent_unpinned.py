def recent_unpinned_memories(memories: list[dict], room_id: str | None = None, limit: int = 10) -> list[dict]:
    safe_limit = max(1, int(limit))
    matched = [
        dict(m) for m in memories
        if not m.get("pinned")
        and not m.get("superseded_by_id")
        and (room_id is None or m.get("room_id") == room_id)
    ]
    return matched[-safe_limit:]
