def validate_relay_payload(payload: dict) -> tuple[bool, str]:
    if not isinstance(payload, dict):
        return False, "payload must be a dict"
    content = payload.get("content")
    if not isinstance(content, str) or not content.strip():
        return False, "content must be a non-empty string"
    room_id = payload.get("room_id")
    if room_id is not None and (not isinstance(room_id, str) or not room_id.strip()):
        return False, "room_id must be a non-empty string when provided"
    return True, "ok"
