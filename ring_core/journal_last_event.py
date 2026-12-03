def get_last_journal_event(events: list[dict]) -> dict | None:
    for evt in reversed(events):
        if isinstance(evt, dict):
            return dict(evt)
    return None
