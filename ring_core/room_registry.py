from ring_core.models import utc_now_iso


def discover_rooms(messages: list[dict], memories: list[dict], projects: list[dict]) -> list[dict]:
    room_ids: set[str] = {"main-ring"}
    for seq in (messages, memories, projects):
        for item in seq:
            rid = item.get("room_id")
            if isinstance(rid, str) and rid.strip():
                room_ids.add(rid.strip())
    rows: list[dict] = []
    for rid in sorted(room_ids):
        rows.append({
            "room_id": rid,
            "messages": sum(1 for m in messages if m.get("room_id") == rid),
            "memories": sum(1 for x in memories if x.get("room_id") == rid and not x.get("superseded_by_id")),
            "projects": sum(1 for p in projects if p.get("room_id") == rid),
            "scanned_at": utc_now_iso(),
        })
    return rows
