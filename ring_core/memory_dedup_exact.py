def deduplicate_exact_memories(memories: list[dict]) -> tuple[list[dict], int]:
    seen_keys: set[tuple[str, str, str]] = set()
    out: list[dict] = []
    removed = 0
    for m in memories:
        room = str(m.get("room_id") or "main-ring")
        kind = str(m.get("kind") or "fact")
        summary = " ".join(str(m.get("summary") or "").strip().split())
        key = (room, kind, summary)
        if summary and key in seen_keys:
            removed += 1
            continue
        if summary:
            seen_keys.add(key)
        out.append(dict(m))
    return out, removed
