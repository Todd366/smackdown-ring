def set_memory_pin_state(memories: list[dict], memory_id: str, pinned: bool) -> tuple[list[dict], bool]:
    target_id = (memory_id or "").strip()
    updated = False
    out: list[dict] = []
    for m in memories:
        item = dict(m)
        if target_id and item.get("memory_id") == target_id:
            item["pinned"] = bool(pinned)
            updated = True
        out.append(item)
    return out, updated
