def distinct_event_types(events: list[dict]) -> list[str]:
    types = {
        str(evt["event_type"]).strip()
        for evt in events
        if isinstance(evt, dict) and str(evt.get("event_type") or "").strip()
    }
    return sorted(types)
