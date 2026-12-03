from typing import Optional


def filter_messages(messages: list[dict], room_id: Optional[str] = None, author_id: Optional[str] = None, limit: int = 50) -> list[dict]:
    out: list[dict] = []
    for msg in messages:
        if room_id and msg.get("room_id") != room_id:
            continue
        if author_id and msg.get("author_id") != author_id:
            continue
        out.append(dict(msg))
    return out[-max(1, int(limit)) :]
