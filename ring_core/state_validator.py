def check_memory_records(memories: list[dict]) -> dict:
    missing_id = 0
    missing_summary = 0
    broken_supersedes = 0
    known_ids = {str(m.get("memory_id")) for m in memories if m.get("memory_id")}
    for m in memories:
        if not m.get("memory_id"):
            missing_id += 1
        if not str(m.get("summary") or "").strip():
            missing_summary += 1
        sup_by = m.get("superseded_by_id")
        if sup_by and str(sup_by) not in known_ids:
            broken_supersedes += 1
    return {
        "total_memories": len(memories),
        "missing_id": missing_id,
        "missing_summary": missing_summary,
        "broken_supersedes": broken_supersedes,
        "clean": (missing_id == 0 and missing_summary == 0 and broken_supersedes == 0),
    }
