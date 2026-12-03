def get_participant_record(participants: dict[str, dict], participant_id: str) -> dict | None:
    pid = (participant_id or "").strip()
    if not pid or pid not in participants:
        return None
    rec = dict(participants[pid])
    rec.setdefault("participant_id", pid)
    return rec
