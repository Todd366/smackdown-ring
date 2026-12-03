def verify_monotonic_journal_ids(events: list[dict]) -> dict:
    seen_ids: set[str] = set()
    duplicates: list[str] = []
    missing_type = 0
    for evt in events:
        if not isinstance(evt, dict):
            continue
        if not evt.get("event_type"):
            missing_type += 1
        eid = evt.get("event_id")
        if isinstance(eid, str) and eid.strip():
            clean_id = eid.strip()
            if clean_id in seen_ids:
                duplicates.append(clean_id)
            else:
                seen_ids.add(clean_id)
    return {
        "total_checked": len(events),
        "unique_event_ids": len(seen_ids),
        "duplicate_ids": duplicates,
        "missing_event_type": missing_type,
        "ok": (len(duplicates) == 0 and missing_type == 0),
    }
