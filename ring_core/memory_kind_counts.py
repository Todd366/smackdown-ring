from collections import Counter


def count_active_by_kind(memories: list[dict], room_id: str | None = None) -> dict[str, int]:
    counts: Counter[str] = Counter()
    for m in memories:
        if m.get("superseded_by_id"):
            continue
        if room_id and m.get("room_id") != room_id:
            continue
        kind = str(m.get("kind") or "fact").strip() or "fact"
        counts[kind] += 1
    return dict(sorted(counts.items()))
