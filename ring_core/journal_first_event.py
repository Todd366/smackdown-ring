def get_first_journal_event(events: list[dict]) -> dict | None:
    for evt in events:
        if isinstance(evt, dict):
            return dict(evt)
    return None
