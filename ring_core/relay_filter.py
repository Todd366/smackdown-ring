def filter_relay_targets(targets: list[str], active_participant_ids: set[str] | None = None) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for raw in targets:
        if not isinstance(raw, str):
            continue
        pid = raw.strip()
        if not pid or pid in seen:
            continue
        if active_participant_ids is not None and pid not in active_participant_ids:
            continue
        seen.add(pid)
        out.append(pid)
    return out
