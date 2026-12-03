def build_handoff_items(room_id: str, memories: list[dict]) -> list[str]:
    scoped = [m for m in memories if m.get("room_id") == room_id and not m.get("superseded_by_id")]
    decisions = [m for m in scoped if m.get("kind") == "decision"]
    rules = [m for m in scoped if m.get("kind") == "rule"]
    items: list[str] = []
    for r in rules:
        items.append(f"[RULE] {r.get('summary', '')}")
    for d in decisions:
        items.append(f"[DECISION] {d.get('summary', '')}")
    return items
