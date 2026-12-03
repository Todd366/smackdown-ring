from typing import Optional


def recent_room_events(messages: list[dict], memories: list[dict], room_id: str, limit: int = 20) -> list[dict]:
    safe_limit = max(1, int(limit))
    events: list[dict] = []
    for m in messages:
        if m.get("room_id") == room_id:
            events.append({
                "kind": "message",
                "id": m.get("message_id"),
                "author_id": m.get("author_id"),
                "timestamp": m.get("created_at"),
                "summary": str(m.get("content", ""))[:200],
            })
    for x in memories:
        if x.get("room_id") == room_id and not x.get("superseded_by_id"):
            events.append({
                "kind": "memory",
                "id": x.get("memory_id"),
                "author_id": x.get("author_id"),
                "timestamp": x.get("created_at"),
                "summary": str(x.get("summary", ""))[:200],
            })
    return events[-safe_limit:]
