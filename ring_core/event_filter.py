from typing import Optional


def filter_journal_events(events: list[dict], event_type: Optional[str] = None, since_iso: Optional[str] = None) -> list[dict]:
    out: list[dict] = []
    for evt in events:
        if not isinstance(evt, dict):
            continue
        if event_type and evt.get("event_type") != event_type:
            continue
        ts = str(evt.get("recorded_at") or "")
        if since_iso and ts and ts < since_iso:
            continue
        out.append(dict(evt))
    return out
