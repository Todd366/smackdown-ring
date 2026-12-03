def resolve_target_names(targets: list[str], participants: dict[str, dict]) -> list[str]:
    out: list[str] = []
    for raw in targets:
        if not isinstance(raw, str):
            continue
        pid = raw.strip()
        if not pid:
            continue
        rec = participants.get(pid)
        label = rec.get("name") if isinstance(rec, dict) and rec.get("name") else pid
        out.append(str(label))
    return out
