def pinned_vs_unpinned(memories: list[dict], room_id: str | None = None) -> dict[str, int]:
    active = [
        m for m in memories
        if not m.get("superseded_by_id") and (room_id is None or m.get("room_id") == room_id)
    ]
    pinned = sum(1 for m in active if m.get("pinned"))
    unpinned = len(active) - pinned
    return {"active_total": len(active), "pinned": pinned, "unpinned": unpinned}
