def count_journal_events(events: list[dict]) -> int:
    return sum(1 for evt in events if isinstance(evt, dict))
