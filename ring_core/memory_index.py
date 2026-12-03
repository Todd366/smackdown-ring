from collections import defaultdict


def index_memories_by_tag(memories: list[dict]) -> dict[str, list[str]]:
    idx: dict[str, list[str]] = defaultdict(list)
    for m in memories:
        if m.get("superseded_by_id"):
            continue
        mid = m.get("memory_id")
        if not mid:
            continue
        for tag in (m.get("tags") or []):
            t = str(tag).strip().lower()
            if t:
                idx[t].append(mid)
    return dict(idx)


def find_by_tags(memories: list[dict], tags: list[str], match_all: bool = False) -> list[dict]:
    wanted = [str(t).strip().lower() for t in tags if str(t).strip()]
    if not wanted:
        return []
    wanted_set = set(wanted)
    out: list[dict] = []
    for m in memories:
        if m.get("superseded_by_id"):
            continue
        present = {str(t).strip().lower() for t in (m.get("tags") or [])}
        matched = (wanted_set.issubset(present)) if match_all else bool(wanted_set & present)
        if matched:
            out.append(dict(m))
    return out
