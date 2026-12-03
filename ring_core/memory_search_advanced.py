from typing import Optional


def query_memories_filtered(
    memories: list[dict],
    author_id: Optional[str] = None,
    kind: Optional[str] = None,
    room_id: Optional[str] = None,
    include_superseded: bool = False,
) -> list[dict]:
    out: list[dict] = []
    for m in memories:
        if not include_superseded and m.get("superseded_by_id"):
            continue
        if author_id and m.get("author_id") != author_id:
            continue
        if kind and m.get("kind") != kind:
            continue
        if room_id and m.get("room_id") != room_id:
            continue
        out.append(dict(m))
    return out
