from collections import Counter


def tally_positions(memories: list[dict], topic_tag: str) -> dict:
    tag = (topic_tag or "").strip().lower()
    matching = [
        m
        for m in memories
        if not m.get("superseded_by_id")
        and tag in [str(t).lower() for t in (m.get("tags") or [])]
    ]
    by_author = Counter(m.get("author_id", "unknown") for m in matching)
    by_kind = Counter(m.get("kind", "fact") for m in matching)
    return {
        "topic_tag": tag,
        "active_entries": len(matching),
        "distinct_authors": len(by_author),
        "entries_by_author": dict(by_author),
        "entries_by_kind": dict(by_kind),
        "entries": matching,
    }
