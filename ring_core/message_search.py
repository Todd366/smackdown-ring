def search_messages(messages: list[dict], keyword: str, room_id: str | None = None) -> list[dict]:
    needle = (keyword or "").strip().lower()
    if not needle:
        return []
    out: list[dict] = []
    for msg in messages:
        if room_id and msg.get("room_id") != room_id:
            continue
        content = str(msg.get("content") or "")
        if needle in content.lower():
            out.append(dict(msg))
    return out
