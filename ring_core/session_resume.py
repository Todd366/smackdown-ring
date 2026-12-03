from ring_core.models import utc_now_iso


def build_resume_packet(room_id: str, session_label: str, active_memories: list[dict], recent_messages: list[dict]) -> dict:
    pinned = [m for m in active_memories if m.get("pinned")]
    return {
        "room_id": room_id,
        "session_label": session_label,
        "resumed_at": utc_now_iso(),
        "pinned_memories": pinned,
        "recent_messages": recent_messages[-10:],
    }
