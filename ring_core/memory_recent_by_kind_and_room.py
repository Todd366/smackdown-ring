def recent_memories_filtered(
    memories: list[dict],
    kind: str | None = None,
    room_id: str | None = None,
    limit: int = 10,
) -> list[dict]:
    safe_limit = max(1, int(limit))
    wanted_kind = (kind or "").strip().lower() or None
    wanted_room = (room_id or "").strip() or None
    matched = [
        dict(m) for m in memories
        if not m.get("superseded_by_id")
        and (wanted_kind is None or str(m.get("kind") or "").strip().lower() == wanted_kind)
        and (wanted_room is None or m.get("room_id") == wanted_room)
    ]
    return matched[-safe_limit:]
