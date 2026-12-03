def format_memory_bullets(memories: list[dict], max_items: int = 20) -> list[str]:
    safe_max = max(1, int(max_items))
    out: list[str] = []
    for m in memories[:safe_max]:
        mid = m.get("memory_id") or "mem-?"
        kind = m.get("kind") or "fact"
        summary = str(m.get("summary") or "").strip()
        pin = " [PIN]" if m.get("pinned") else ""
        out.append(f"- [{kind}]{pin} ({mid}): {summary}")
    return out
