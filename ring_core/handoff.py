from typing import Optional

from ring_core.models import utc_now_iso


def build_handoff_pack(
    room_id: str,
    target_system: str,
    memories: list[dict],
    messages: list[dict],
    artifacts: list[dict],
    max_memories: int = 25,
    max_messages: int = 15,
) -> dict:
    pinned = [m for m in memories if m.get("pinned") and not m.get("superseded_by_id")]
    active_mems = [m for m in memories if not m.get("superseded_by_id")][-max_memories:]
    recent_msgs = messages[-max_messages:]
    recent_arts = artifacts[-10:]

    sections: list[str] = [
        f"# SESSION HANDOFF -> {target_system} (Room: {room_id})",
        f"Generated: {utc_now_iso()}",
        f"Counts: {len(active_mems)} active memories ({len(pinned)} pinned), "
        f"{len(recent_msgs)} recent messages, {len(recent_arts)} artifacts",
        "",
        "## Pinned Invariants & Decisions",
    ]
    if pinned:
        for p in pinned:
            sections.append(f"- [{p.get('kind', 'fact')}] {p.get('summary', '')}")
    else:
        sections.append("- None pinned yet.")

    sections.append("")
    sections.append("## Recent Ring Messages")
    if recent_msgs:
        for msg in recent_msgs:
            author = msg.get("author_id", "unknown")
            content = str(msg.get("content", "")).replace("\n", " ")[:300]
            sections.append(f"- **{author}**: {content}")
    else:
        sections.append("- No recent messages.")

    sections.append("")
    sections.append("## Available Artifacts")
    if recent_arts:
        for art in recent_arts:
            sections.append(
                f"- `{art.get('artifact_id')}` ({art.get('filename')}, sha256=`{str(art.get('sha256', ''))[:12]}`)"
            )
    else:
        sections.append("- No artifacts attached.")

    return {
        "room_id": room_id,
        "target_system": target_system,
        "pinned_count": len(pinned),
        "active_memory_count": len(active_mems),
        "message_count": len(recent_msgs),
        "artifact_count": len(recent_arts),
        "handoff_markdown": "\n".join(sections),
        "generated_at": utc_now_iso(),
    }
