def count_room_projects(projects: dict[str, dict], room_id: str) -> int:
    rid = (room_id or "").strip()
    if not rid:
        return 0
    return sum(
        1 for rec in projects.values()
        if isinstance(rec, dict) and rec.get("room_id", "main-ring") == rid
    )
