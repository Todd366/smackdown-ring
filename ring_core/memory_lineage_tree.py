def build_supersession_map(memories: list[dict]) -> dict[str, str]:
    mapping: dict[str, str] = {}
    for m in memories:
        mid = m.get("memory_id")
        sup_by = m.get("superseded_by_id")
        if isinstance(mid, str) and mid and isinstance(sup_by, str) and sup_by:
            mapping[mid] = sup_by
    return mapping
