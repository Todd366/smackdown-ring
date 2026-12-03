def multi_room_stats(rooms: list[str], memories: list[dict], messages: list[dict]) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for r in rooms:
        rid = str(r).strip()
        if not rid:
            continue
        rmem = [m for m in memories if m.get("room_id") == rid and not m.get("superseded_by_id")]
        rmsg = [x for x in messages if x.get("room_id") == rid]
        out[rid] = {
            "active_memories": len(rmem),
            "pinned_memories": sum(1 for x in rmem if x.get("pinned")),
            "messages": len(rmsg),
        }
    return out
