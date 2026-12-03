def count_room_artifacts(artifacts: dict[str, dict], room_id: str) -> int:
    rid = (room_id or "").strip()
    if not rid:
        return 0
    return sum(
        1 for rec in artifacts.values()
        if isinstance(rec, dict) and rec.get("room_id") == rid
    )
