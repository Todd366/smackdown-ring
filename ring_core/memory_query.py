from collections import Counter
from typing import Optional


def search_memories(
    memories: list[dict],
    query: str = "",
    room_id: Optional[str] = None,
    thread_id: Optional[str] = None,
    kind: Optional[str] = None,
    tag: Optional[str] = None,
    pinned_only: bool = False,
    active_only: bool = True,
) -> list[dict]:
    q = (query or "").strip().lower()
    results: list[dict] = []
    for m in memories:
        if room_id and m.get("room_id") != room_id:
            continue
        if thread_id and m.get("thread_id") != thread_id:
            continue
        if kind and m.get("kind") != kind:
            continue
        if pinned_only and not m.get("pinned"):
            continue
        if active_only and m.get("superseded_by_id"):
            continue
        tags = [str(t).lower() for t in (m.get("tags") or [])]
        if tag and tag.strip().lower() not in tags:
            continue
        if q:
            haystack = " ".join(
                [
                    str(m.get("summary", "")),
                    str(m.get("author_id", "")),
                    str(m.get("kind", "")),
                    " ".join(tags),
                ]
            ).lower()
            if q not in haystack:
                continue
        results.append(dict(m))
    return results


def memory_stats(memories: list[dict]) -> dict:
    by_kind = Counter(m.get("kind", "unknown") for m in memories)
    by_room = Counter(m.get("room_id", "main-ring") for m in memories)
    pinned_count = sum(1 for m in memories if m.get("pinned"))
    superseded_count = sum(1 for m in memories if m.get("superseded_by_id"))
    compacted_count = sum(1 for m in memories if m.get("compacted_into_id"))
    return {
        "total": len(memories),
        "pinned": pinned_count,
        "superseded": superseded_count,
        "compacted": compacted_count,
        "by_kind": dict(by_kind),
        "by_room": dict(by_room),
    }
