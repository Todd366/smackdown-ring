MAX_PINNED_DEFAULT = 25


def select_effective_pins(memories: list[dict], room_id: str | None = None, limit: int = MAX_PINNED_DEFAULT) -> list[dict]:
    safe_limit = max(1, int(limit))
    out: list[dict] = []
    for m in reversed(memories):
        if m.get("superseded_by_id"):
            continue
        if room_id and m.get("room_id") != room_id:
            continue
        if m.get("pinned"):
            out.append(dict(m))
            if len(out) >= safe_limit:
                break
    out.reverse()
    return out
