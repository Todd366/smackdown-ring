from ring_core.models import utc_now_iso


def build_handoff_card(
    room_id: str,
    from_agent: str,
    to_agent: str,
    pinned_count: int,
    note: str,
) -> dict:
    return {
        "room_id": room_id,
        "from_agent": from_agent,
        "to_agent": to_agent,
        "pinned_count": int(pinned_count),
        "note": str(note).strip(),
        "created_at": utc_now_iso(),
    }
