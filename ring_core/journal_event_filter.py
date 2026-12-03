def filter_journal_events(events: list[dict], event_type: str | None = None, limit: int = 50) -> list[dict]:
    safe_limit = max(1, int(limit))
    out: list[dict] = []
    for evt in events:
        if not isinstance(evt, dict):
            continue
        if event_type and evt.get("event_type") != event_type:
            continue
        out.append(dict(evt))
    return out[-safe_limit:]
