from typing import Optional


def rank_memories(memories: list[dict], query: str = "", room_id: Optional[str] = None, limit: int = 20) -> list[dict]:
    terms = [t.strip().lower() for t in (query or "").split() if t.strip()]
    scored: list[tuple[int, int, dict]] = []
    for idx, m in enumerate(memories):
        if m.get("superseded_by_id"):
            continue
        if room_id and m.get("room_id") != room_id:
            continue
        score = 0
        if m.get("pinned"):
            score += 50
        if m.get("kind") in ("rule", "decision", "checkpoint"):
            score += 15
        haystack = " ".join([
            str(m.get("summary", "")),
            str(m.get("kind", "")),
            " ".join(str(t) for t in (m.get("tags") or [])),
        ]).lower()
        for term in terms:
            if term in haystack:
                score += 25
        if terms and score < 25:
            continue
        scored.append((score, idx, dict(m)))
    scored.sort(key=lambda item: (-item[0], -item[1]))
    return [item[2] for item in scored[: max(1, int(limit))]]
