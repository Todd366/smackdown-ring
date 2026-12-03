def recent_memories_in_room(memories: list[dict], room_id: str, limit: int = 10) -> list[dict]:
    safe_limit = max(1, int(limit))
    rid = (room_id or "").strip()
    if not rid:
        return []
    matched = [
        dict(m) for m in memories
        if m.get("room_id") == rid and not m.get("superseded_by_id")
    ]
    return matched[-safe_limit:]
