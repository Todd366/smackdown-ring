def list_room_authors(messages: list[dict], memories: list[dict], room_id: str) -> list[str]:
    seen: list[str] = []
    for src in (messages, memories):
        for item in src:
            if item.get("room_id") != room_id:
                continue
            aid = item.get("author_id")
            if isinstance(aid, str) and aid.strip() and aid.strip() not in seen:
                seen.append(aid.strip())
    return seen
