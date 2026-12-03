from collections import Counter


def summarize_participants(participants: dict[str, dict], messages: list[dict]) -> list[dict]:
    msg_counts = Counter(m.get("author_id") for m in messages if m.get("author_id"))
    rows: list[dict] = []
    for pid, rec in sorted(participants.items()):
        rows.append({
            "participant_id": pid,
            "platform_name": rec.get("platform_name"),
            "status": rec.get("status"),
            "connection_mode": rec.get("connection_mode"),
            "accepts_challenges": bool(rec.get("accepts_challenges", True)),
            "messages_posted": msg_counts.get(pid, 0),
        })
    return rows
