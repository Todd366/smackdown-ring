def list_superseded_memories(memories: list[dict], room_id: str | None = None) -> list[dict]:
    out: list[dict] = []
    for m in memories:
        if not m.get("superseded_by_id"):
            continue
        if room_id and m.get("room_id") != room_id:
            continue
        out.append(dict(m))
    return out
