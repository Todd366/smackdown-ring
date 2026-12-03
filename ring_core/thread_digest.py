from ring_core.models import utc_now_iso


def build_thread_digest(room_id: str, thread_id: str, messages: list[dict], memories: list[dict]) -> dict:
    t_msgs = [
        m for m in messages
        if m.get("room_id") == room_id and m.get("thread_id") == thread_id
    ]
    t_mems = [
        x for x in memories
        if x.get("room_id") == room_id and x.get("thread_id") == thread_id and not x.get("superseded_by_id")
    ]
    authors = []
    for m in t_msgs:
        a = m.get("author_id")
        if a and a not in authors:
            authors.append(a)
    return {
        "room_id": room_id,
        "thread_id": thread_id,
        "generated_at": utc_now_iso(),
        "message_count": len(t_msgs),
        "memory_count": len(t_mems),
        "participants": authors,
        "latest_message": t_msgs[-1].get("content") if t_msgs else None,
    }
