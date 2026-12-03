def queue_failed_targets(targets: list[str], delivered_targets: set[str]) -> list[str]:
    done = {str(x).strip() for x in delivered_targets if str(x).strip()}
    queued: list[str] = []
    for raw in targets:
        if not isinstance(raw, str):
            continue
        pid = raw.strip()
        if pid and pid not in done and pid not in queued:
            queued.append(pid)
    return queued
