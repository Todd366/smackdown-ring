def memories_with_tag(memories: list[dict], tag: str, room_id: str | None = None) -> list[dict]:
    needle = (tag or "").strip().lower()
    if not needle:
        return []
    out: list[dict] = []
    for m in memories:
        if m.get("superseded_by_id"):
            continue
        if room_id and m.get("room_id") != room_id:
            continue
        tags = [str(t).strip().lower() for t in (m.get("tags") or [])]
        if needle in tags:
            out.append(dict(m))
    return out
