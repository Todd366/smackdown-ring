from ring_core.models import utc_now_iso


def build_relay_receipt(message_id: str, target_participant_id: str, status: str = "delivered") -> dict:
    return {
        "ring_message_id": message_id,
        "target_participant_id": target_participant_id,
        "status": status,
        "acknowledged_at": utc_now_iso(),
    }
