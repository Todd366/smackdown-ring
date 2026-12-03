def event_seq_bounds(events: list[dict]) -> dict:
    seqs: list[int] = []
    for evt in events:
        if isinstance(evt, dict) and isinstance(evt.get("seq"), int):
            seqs.append(evt["seq"])
    if not seqs:
        return {"has_seq": False, "min_seq": None, "max_seq": None, "count": 0}
    return {
        "has_seq": True,
        "min_seq": min(seqs),
        "max_seq": max(seqs),
        "count": len(seqs),
    }
