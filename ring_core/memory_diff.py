def diff_memory_lists(before: list[dict], after: list[dict]) -> dict:
    before_ids = {m.get("memory_id") for m in before if m.get("memory_id")}
    after_ids = {m.get("memory_id") for m in after if m.get("memory_id")}
    added = [dict(m) for m in after if m.get("memory_id") and m.get("memory_id") not in before_ids]
    removed_ids = sorted(x for x in (before_ids - after_ids) if x)
    return {
        "added_count": len(added),
        "removed_count": len(removed_ids),
        "added": added,
        "removed_ids": removed_ids,
    }
