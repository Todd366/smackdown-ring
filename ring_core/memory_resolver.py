def resolve_memory_conflicts(memories: list[dict]) -> dict:
    active = [dict(m) for m in memories if not m.get("superseded_by_id")]
    by_key: dict[tuple[str, str], list[dict]] = {}
    for m in active:
        key = (str(m.get("room_id", "main-ring")), str(m.get("kind", "fact")))
        by_key.setdefault(key, []).append(m)
    groups = []
    for (room_id, kind), items in sorted(by_key.items()):
        pinned_items = [x for x in items if x.get("pinned")]
        if len(pinned_items) > 1:
            groups.append({
                "room_id": room_id,
                "kind": kind,
                "multiple_pinned_count": len(pinned_items),
                "memory_ids": [x.get("memory_id") for x in pinned_items],
            })
    return {
        "active_count": len(active),
        "multi_pinned_groups": groups,
        "has_multi_pinned_warnings": len(groups) > 0,
    }
