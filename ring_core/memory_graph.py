from typing import Optional


def build_memory_lineage(memories: list[dict], memory_id: str) -> dict:
    by_id = {m.get("memory_id"): m for m in memories if m.get("memory_id")}
    target = by_id.get(memory_id)
    if not target:
        return {"found": False, "memory_id": memory_id, "ancestors": [], "descendants": []}

    ancestors: list[dict] = []
    cur = target
    seen_up = {memory_id}
    while cur.get("supersedes_id"):
        parent_id = cur["supersedes_id"]
        if parent_id in seen_up or parent_id not in by_id:
            break
        seen_up.add(parent_id)
        parent = by_id[parent_id]
        ancestors.append(parent)
        cur = parent

    descendants: list[dict] = []
    cur_id = memory_id
    seen_down = {memory_id}
    while True:
        nxt = next(
            (m for m in memories if m.get("supersedes_id") == cur_id and m.get("memory_id") not in seen_down),
            None,
        )
        if not nxt:
            break
        nxt_id = nxt["memory_id"]
        seen_down.add(nxt_id)
        descendants.append(nxt)
        cur_id = nxt_id

    return {
        "found": True,
        "memory_id": memory_id,
        "entry": target,
        "ancestors": list(reversed(ancestors)),
        "descendants": descendants,
    }


def filter_active_head_memories(memories: list[dict], room_id: Optional[str] = None) -> list[dict]:
    out: list[dict] = []
    for m in memories:
        if room_id and m.get("room_id") != room_id:
            continue
        if m.get("superseded_by_id"):
            continue
        out.append(dict(m))
    return out
