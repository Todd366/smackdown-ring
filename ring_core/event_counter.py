from collections import Counter


def top_event_types(events: list[dict], limit: int = 10) -> list[tuple[str, int]]:
    counts: Counter[str] = Counter()
    for evt in events:
        if isinstance(evt, dict) and evt.get("event_type"):
            counts[str(evt["event_type"])] += 1
    ordered = sorted(counts.items(), key=lambda pair: (-pair[1], pair[0]))
    return ordered[: max(1, int(limit))]
