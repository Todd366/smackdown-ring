from ring_core.models import utc_now_iso


def render_full_room_briefing(room_id: str, memories: list[dict], messages: list[dict]) -> str:
    r_mem = [m for m in memories if m.get("room_id") == room_id and not m.get("superseded_by_id")]
    r_msg = [x for x in messages if x.get("room_id") == room_id]
    pinned = [m for m in r_mem if m.get("pinned")]
    lines = [
        f"# ROOM BRIEFING: {room_id}",
        f"Generated: {utc_now_iso()}",
        f"Active Memories: {len(r_mem)} | Pinned: {len(pinned)} | Messages: {len(r_msg)}",
        "",
        "## Pinned Memories",
    ]
    for p in pinned:
        lines.append(f"- [{p.get('kind', 'fact')}] {p.get('summary', '')}")
    if not pinned:
        lines.append("- (none)")
    lines.append("")
    lines.append("## Recent Messages")
    for msg in r_msg[-5:]:
        lines.append(f"- {msg.get('author_id', 'unknown')}: {str(msg.get('content', ''))[:160]}")
    if not r_msg:
        lines.append("- (none)")
    return "\n".join(lines)
