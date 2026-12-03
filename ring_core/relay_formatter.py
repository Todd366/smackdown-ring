def format_relay_markdown(packet_dict: dict) -> str:
    target = packet_dict.get("target_participant_id", "TARGET")
    room = packet_dict.get("room_id", "main-ring")
    msg_id = packet_dict.get("ring_message_id", "")
    payload = packet_dict.get("payload_text", "")
    memories = packet_dict.get("included_memories") or []
    artifacts = packet_dict.get("attached_artifacts") or []
    untrusted = packet_dict.get("untrusted_external_content", True)

    lines = [
        f"## Smackdown Ring Relay -> `{target}`",
        f"- **Room**: `{room}` | **Message**: `{msg_id}` | **Untrusted External**: `{untrusted}`",
        "",
        "### Message Payload",
        "```text",
        payload,
        "```",
    ]
    if memories:
        lines.append("### Included Memory Anchors")
        for m in memories:
            lines.append(f"- **[{m.get('kind', 'fact')}]** {m.get('summary', '')}")
    if artifacts:
        lines.append("### Attached Artifacts")
        for a in artifacts:
            lines.append(f"- `{a.get('artifact_id')}`: {a.get('filename')} ({a.get('size_bytes', 0)} bytes)")
    return "\n".join(lines)
