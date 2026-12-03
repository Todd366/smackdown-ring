from collections import Counter


def message_counts_by_room(messages: list[dict]) -> dict[str, int]:
    counts: Counter[str] = Counter()
    for msg in messages:
        room = str(msg.get("room_id") or "main-ring").strip() or "main-ring"
        counts[room] += 1
    return dict(sorted(counts.items()))
