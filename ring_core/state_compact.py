def prune_superseded_history(memories: list[dict], keep_superseded: bool = True) -> list[dict]:
    if keep_superseded:
        return [dict(m) for m in memories]
    return [dict(m) for m in memories if not m.get("superseded_by_id")]
