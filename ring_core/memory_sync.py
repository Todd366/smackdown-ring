def clone_memories_to_room(memories: list[dict], source_room: str, target_room: str, pinned_only: bool = True) -> tuple[list[dict], int]:
    existing_keys = {
        (m.get("room_id"), m.get("kind"), str(m.get("summary", "")).strip())
        for m in memories
    }
    out = [dict(m) for m in memories]
    cloned = 0
    for m in memories:
        if m.get("room_id") != source_room or m.get("superseded_by_id"):
            continue
        if pinned_only and not m.get("pinned"):
            continue
        summary = str(m.get("summary", "")).strip()
        kind = m.get("kind", "fact")
        key = (target_room, kind, summary)
        if not summary or key in existing_keys:
            continue
        copy_item = dict(m)
        copy_item["room_id"] = target_room
        copy_item["synced_from_room"] = source_room
        out.append(copy_item)
        existing_keys.add(key)
        cloned += 1
    return out, cloned
