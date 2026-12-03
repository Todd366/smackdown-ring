def extract_iso_date(ts: str | None) -> str | None:
    if not isinstance(ts, str) or len(ts) < 10:
        return None
    candidate = ts[:10]
    parts = candidate.split("-")
    if len(parts) == 3 and all(p.isdigit() for p in parts):
        return candidate
    return None
