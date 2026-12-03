def count_active_room_memories(memories: list[dict], room_id: str) -> int:
    rid = (room_id or "").strip()
    if not rid:
        return 0
    return sum(
        1 for m in memories
        if m.get("room_id") == rid and not m.get("superseded_by_id")
    )
