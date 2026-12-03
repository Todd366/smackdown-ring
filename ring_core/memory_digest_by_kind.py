def group_memories_by_kind(memories: list[dict], room_id: str | None = None) -> dict[str, list[dict]]:
    grouped: dict[str, list[dict]] = {}
    for m in memories:
        if m.get("superseded_by_id"):
            continue
        if room_id and m.get("room_id") != room_id:
            continue
        kind = str(m.get("kind") or "fact")
        grouped.setdefault(kind, []).append(dict(m))
    return grouped
