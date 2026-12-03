def normalize_tags(tags: list[str] | None) -> list[str]:
    if not tags:
        return []
    seen: set[str] = set()
    out: list[str] = []
    for raw in tags:
        cleaned = str(raw).strip().lower()
        if cleaned and cleaned not in seen:
            seen.add(cleaned)
            out.append(cleaned)
    return out


def top_tags(memories: list[dict], limit: int = 10) -> list[tuple[str, int]]:
    counts: dict[str, int] = {}
    for m in memories:
        if m.get("superseded_by_id"):
            continue
        for t in normalize_tags(m.get("tags")):
            counts[t] = counts.get(t, 0) + 1
    ordered = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return ordered[: max(1, int(limit))]
