from ring_core.models import utc_now_iso


def format_quick_brief(room_id: str, memories: list[dict], max_items: int = 8) -> str:
    active = [m for m in memories if not m.get("superseded_by_id") and m.get("room_id") == room_id]
    pinned = [m for m in active if m.get("pinned")][-max_items:]
    lines = [
        f"[QUICK BRIEF | Room: {room_id} | {utc_now_iso()}]",
        f"Active Memories: {len(active)} | Shown Pinned: {len(pinned)}",
    ]
    for item in pinned:
        lines.append(f"* ({item.get('kind', 'fact')}) {item.get('summary', '')}")
    return "\n".join(lines)
