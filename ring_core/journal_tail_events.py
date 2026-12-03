def tail_journal_events(events: list[dict], count: int = 20) -> list[dict]:
    safe_count = max(1, int(count))
    clean = [dict(e) for e in events if isinstance(e, dict)]
    return clean[-safe_count:]
