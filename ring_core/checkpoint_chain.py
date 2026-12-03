def extract_checkpoints(memories: list[dict], room_id: str | None = None) -> list[dict]:
    return [
        dict(m) for m in memories
        if m.get("kind") == "checkpoint"
        and not m.get("superseded_by_id")
        and (room_id is None or m.get("room_id") == room_id)
    ]
