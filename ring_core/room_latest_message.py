def latest_room_message(messages: list[dict], room_id: str) -> dict | None:
    for msg in reversed(messages):
        if isinstance(msg, dict) and msg.get("room_id") == room_id:
            return dict(msg)
    return None
