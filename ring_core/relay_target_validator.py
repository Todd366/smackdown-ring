def filter_valid_targets(targets: list[str], known_ids: set[str] | None = None) -> tuple[list[str], list[str]]:
    valid: list[str] = []
    invalid: list[str] = []
    for raw in targets:
        if not isinstance(raw, str) or not raw.strip():
            invalid.append(str(raw))
            continue
        pid = raw.strip()
        if known_ids is not None and pid not in known_ids:
            invalid.append(pid)
            continue
        if pid not in valid:
            valid.append(pid)
    return valid, invalid
