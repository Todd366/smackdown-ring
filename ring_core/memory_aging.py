def partition_memories_by_pin_and_age(memories: list[dict], recent_unpinned_limit: int = 20) -> dict:
    safe_limit = max(1, int(recent_unpinned_limit))
    active = [dict(m) for m in memories if not m.get("superseded_by_id")]
    pinned = [m for m in active if m.get("pinned")]
    unpinned = [m for m in active if not m.get("pinned")]
    recent_unpinned = unpinned[-safe_limit:]
    aged_unpinned = unpinned[: max(0, len(unpinned) - safe_limit)]
    return {
        "pinned": pinned,
        "recent_unpinned": recent_unpinned,
        "aged_unpinned": aged_unpinned,
        "aged_count": len(aged_unpinned),
    }
