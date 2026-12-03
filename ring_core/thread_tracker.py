from collections import defaultdict
from typing import Optional


def summarize_threads(messages: list[dict], room_id: Optional[str] = None) -> list[dict]:
    grouped: dict[str, list[dict]] = defaultdict(list)
    for msg in messages:
        if room_id and msg.get("room_id") != room_id:
            continue
        tid = msg.get("thread_id") or "__unthreaded__"
        grouped[tid].append(msg)
    out: list[dict] = []
    for tid, items in grouped.items():
        authors = []
        for item in items:
            a = item.get("author_id")
            if a and a not in authors:
                authors.append(a)
        out.append({
            "thread_id": None if tid == "__unthreaded__" else tid,
            "message_count": len(items),
            "participants": authors,
            "first_message_id": items[0].get("message_id"),
            "last_message_id": items[-1].get("message_id"),
            "last_activity_at": items[-1].get("created_at"),
        })
    return out
