def recent_pinned_by_kind(
    memories: list[dict],
    kind: str,
    room_id: str | None = None,
    limit: int = 10,
) -> list[dict]:
    safe_limit = max(1, int(limit))
    wanted_kind = (kind or "").strip().lower()
    if not wanted_kind:
        return []
    matched = [
        dict(m) for m in memories
        if m.get("pinned")
        and not m.get("superseded_by_id")
        and str(m.get("kind") or "").strip().lower() == wanted_kind
        and (room_id is None or m.get("room_id") == room_id)
    ]
    return matched[-safe_limit:]
