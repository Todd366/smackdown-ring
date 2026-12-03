def prioritize_memories(memories: list[dict], room_id: str | None = None) -> list[dict]:
    active = [
        dict(m) for m in memories
        if not m.get("superseded_by_id") and (room_id is None or m.get("room_id") == room_id)
    ]
    kind_rank = {"rule": 0, "decision": 1, "checkpoint": 2, "challenge_outcome": 3, "fact": 4}
    return sorted(
        active,
        key=lambda m: (
            0 if m.get("pinned") else 1,
            kind_rank.get(str(m.get("kind") or "fact"), 9),
        ),
    )
