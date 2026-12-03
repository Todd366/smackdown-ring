def filter_participants(participants: dict[str, dict], status: str | None = None, connection_mode: str | None = None) -> list[dict]:
    out: list[dict] = []
    for pid, rec in sorted(participants.items()):
        if status and rec.get("status") != status:
            continue
        if connection_mode and rec.get("connection_mode") != connection_mode:
            continue
        row = dict(rec)
        row.setdefault("participant_id", pid)
        out.append(row)
    return out
