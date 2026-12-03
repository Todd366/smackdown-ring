def fit_memories_to_char_budget(memories: list[dict], max_chars: int = 4000) -> list[dict]:
    safe_budget = max(120, int(max_chars))
    ordered = sorted(
        [dict(m) for m in memories if not m.get("superseded_by_id")],
        key=lambda m: (0 if m.get("pinned") else 1),
    )
    selected: list[dict] = []
    used = 0
    for item in ordered:
        line = f"[{item.get('kind', 'fact')}] {item.get('summary', '')}"
        cost = len(line) + 1
        if selected and (used + cost) > safe_budget:
            continue
        if not selected and cost > safe_budget:
            truncated = dict(item)
            truncated["summary"] = str(item.get("summary", ""))[: safe_budget - 20]
            selected.append(truncated)
            break
        selected.append(item)
        used += cost
    return selected
