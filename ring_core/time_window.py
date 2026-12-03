def within_iso_window(ts: str | None, start_iso: str | None = None, end_iso: str | None = None) -> bool:
    if not ts:
        return start_iso is None and end_iso is None
    if start_iso and ts < start_iso:
        return False
    if end_iso and ts > end_iso:
        return False
    return True
