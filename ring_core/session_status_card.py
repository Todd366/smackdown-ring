from ring_core.models import utc_now_iso


def build_session_status(session_id: str, room_id: str, active_memories: int, pinned_memories: int) -> dict:
    return {
        "session_id": session_id,
        "room_id": room_id,
        "active_memories": int(active_memories),
        "pinned_memories": int(pinned_memories),
        "updated_at": utc_now_iso(),
    }
