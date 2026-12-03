def targets_by_mode(participants: dict[str, dict], mode: str) -> list[str]:
    wanted = (mode or "").strip().lower()
    if not wanted:
        return []
    out: list[str] = []
    for pid, rec in participants.items():
        if not isinstance(rec, dict):
            continue
        pmode = str(rec.get("mode") or "").strip().lower()
        if pmode == wanted:
            out.append(str(pid))
    return sorted(out)
