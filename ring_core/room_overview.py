from ring_core.models import utc_now_iso


def summarize_room(room_id: str, memories: list[dict], messages: list[dict], projects: dict[str, dict]) -> dict:
    active_mem = [m for m in memories if m.get("room_id") == room_id and not m.get("superseded_by_id")]
    r_msgs = [x for x in messages if x.get("room_id") == room_id]
    r_projs = [p for p in projects.values() if p.get("room_id", "main-ring") == room_id]
    return {
        "room_id": room_id,
        "generated_at": utc_now_iso(),
        "active_memories": len(active_mem),
        "pinned_memories": sum(1 for m in active_mem if m.get("pinned")),
        "messages": len(r_msgs),
        "projects": len(r_projs),
    }
