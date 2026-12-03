from typing import Optional


def compose_checkpoint_summary(
    room_id: str,
    memories: list[dict],
    thread_id: Optional[str] = None,
    max_items: int = 12,
) -> str:
    scoped = [
        m for m in memories
        if m.get("room_id") == room_id
        and (thread_id is None or m.get("thread_id") == thread_id)
        and not m.get("superseded_by_id")
    ]
    pinned = [m for m in scoped if m.get("pinned")][-max_items:]
    recent = [m for m in scoped if not m.get("pinned")][-max_items:]
    lines = [f"Checkpoint [{room_id}" + (f"/{thread_id}" if thread_id else "") + "]"]
    if pinned:
        lines.append("Pinned: " + "; ".join(str(x.get("summary", "")) for x in pinned))
    if recent:
        lines.append("Recent: " + "; ".join(str(x.get("summary", "")) for x in recent))
    return " | ".join(lines)[:3900]
