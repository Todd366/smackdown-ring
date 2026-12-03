def detect_duplicate_summaries(memories: list[dict]) -> list[dict]:
    seen: dict[str, str] = {}
    dupes: list[dict] = []
    for m in memories:
        if m.get("superseded_by_id"):
            continue
        key = " ".join(str(m.get("summary", "")).lower().split())
        mid = str(m.get("memory_id", ""))
        if not key or not mid:
            continue
        if key in seen:
            dupes.append({"memory_id": mid, "duplicate_of": seen[key], "summary": m.get("summary")})
        else:
            seen[key] = mid
    return dupes
