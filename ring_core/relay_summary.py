def summarize_relay_bundle(bundle: dict) -> dict:
    packets = bundle.get("packets") or []
    targets = [p.get("target_participant_id") for p in packets if p.get("target_participant_id")]
    return {
        "ring_message_id": bundle.get("ring_message_id"),
        "room_id": bundle.get("room_id"),
        "packet_count": len(packets),
        "targets": targets,
    }
