from typing import Optional


def timeline_entries(
    memories: list[dict],
    room_id: Optional[str] = None,
    since_iso: Optional[str] = None,
    limit: int = 100,
) -> list[dict]:
    out: list[dict] = []
    for m in memories:
        if room_id and m.get("room_id") != room_id:
            continue
        created = str(m.get("created_at") or "")
        if since_iso and created and created < since_iso:
            continue
        out.append(dict(m))
    return out[-max(1, int(limit)) :]
