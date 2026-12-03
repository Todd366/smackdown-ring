def select_by_ids(memories: list[dict], memory_ids: list[str]) -> list[dict]:
    wanted = [str(x).strip() for x in memory_ids if str(x).strip()]
    if not wanted:
        return []
    by_id = {str(m.get("memory_id")): dict(m) for m in memories if m.get("memory_id")}
    return [by_id[mid] for mid in wanted if mid in by_id]
