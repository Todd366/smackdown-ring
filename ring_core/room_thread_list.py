def list_room_threads(messages: list[dict], room_id: str) -> list[str]:
    seen: list[str] = []
    for msg in messages:
        if msg.get("room_id") != room_id:
            continue
        tid = msg.get("thread_id")
        if isinstance(tid, str) and tid.strip() and tid.strip() not in seen:
            seen.append(tid.strip())
    return seen
