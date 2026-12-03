from ring_core.models import utc_now_iso


def build_relay_batch(room_id: str, source_id: str, targets: list[str], content: str) -> dict:
    clean_targets = []
    for t in targets:
        if isinstance(t, str) and t.strip() and t.strip() not in clean_targets:
            clean_targets.append(t.strip())
    return {
        "room_id": room_id,
        "source_id": source_id,
        "targets": clean_targets,
        "target_count": len(clean_targets),
        "content": content,
        "created_at": utc_now_iso(),
    }
