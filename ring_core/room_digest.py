from ring_core.models import utc_now_iso


def build_room_digest(room_id: str, messages: list[dict], memories: list[dict], projects: list[dict]) -> dict:
    rm = [m for m in messages if m.get("room_id") == room_id]
    r_mem = [x for x in memories if x.get("room_id") == room_id and not x.get("superseded_by_id")]
    r_proj = [p for p in projects if p.get("room_id") == room_id]
    authors = sorted({str(m.get("author_id", "")) for m in rm if m.get("author_id")})
    pinned = [x for x in r_mem if x.get("pinned")]
    return {
        "room_id": room_id,
        "generated_at": utc_now_iso(),
        "message_count": len(rm),
        "active_memory_count": len(r_mem),
        "pinned_memory_count": len(pinned),
        "project_count": len(r_proj),
        "participants_seen": authors,
        "latest_message_id": rm[-1].get("message_id") if rm else None,
    }
