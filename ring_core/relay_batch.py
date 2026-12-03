from ring_core.models import utc_now_iso


def build_multi_target_relay_bundle(
    message_id: str,
    room_id: str,
    payload_text: str,
    targets: list[str],
    included_memories: list[dict],
    attached_artifacts: list[dict],
) -> dict:
    clean_targets = [t.strip() for t in targets if isinstance(t, str) and t.strip()]
    packets = [
        {
            "target_participant_id": tgt,
            "ring_message_id": message_id,
            "room_id": room_id,
            "payload_text": payload_text,
            "included_memories": list(included_memories),
            "attached_artifacts": list(attached_artifacts),
            "untrusted_external_content": True,
        }
        for tgt in clean_targets
    ]
    return {
        "ring_message_id": message_id,
        "room_id": room_id,
        "target_count": len(packets),
        "generated_at": utc_now_iso(),
        "packets": packets,
    }
