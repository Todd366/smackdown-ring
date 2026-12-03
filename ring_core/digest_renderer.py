def render_room_digest_text(digest: dict) -> str:
    room = digest.get("room_id", "main-ring")
    msgs = digest.get("message_count", 0)
    mems = digest.get("active_memory_count", 0)
    pins = digest.get("pinned_memory_count", 0)
    parts = ", ".join(digest.get("participants_seen") or []) or "none"
    return (
        f"Room `{room}` | Messages: {msgs} | Active Memories: {mems} "
        f"(Pinned: {pins}) | Participants: {parts}"
    )
