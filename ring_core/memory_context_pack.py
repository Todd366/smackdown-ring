from ring_core.models import utc_now_iso


def assemble_context_pack(
    room_id: str,
    memories: list[dict],
    max_pinned: int = 15,
    max_recent: int = 15,
) -> dict:
    active = [m for m in memories if m.get("room_id") == room_id and not m.get("superseded_by_id")]
    pinned = [dict(m) for m in active if m.get("pinned")][-max(1, int(max_pinned)) :]
    recent = [dict(m) for m in active if not m.get("pinned")][-max(1, int(max_recent)) :]
    return {
        "room_id": room_id,
        "generated_at": utc_now_iso(),
        "pinned": pinned,
        "recent": recent,
        "total_active": len(active),
    }
