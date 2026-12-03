def filter_by_kinds(memories: list[dict], kinds: list[str], room_id: str | None = None) -> list[dict]:
    wanted = {str(k).strip().lower() for k in kinds if str(k).strip()}
    if not wanted:
        return []
    out: list[dict] = []
    for m in memories:
        if m.get("superseded_by_id"):
            continue
        if room_id and m.get("room_id") != room_id:
            continue
        if str(m.get("kind") or "").strip().lower() in wanted:
            out.append(dict(m))
    return out
