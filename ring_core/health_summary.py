from ring_core.models import utc_now_iso


def build_system_health_card(
    participants_count: int,
    projects_count: int,
    artifacts_count: int,
    messages_count: int,
    memories_count: int,
    journal_healthy: bool,
    checksum_ok: bool | None,
) -> dict:
    overall_ok = bool(journal_healthy) and (checksum_ok is not False)
    return {
        "status": "healthy" if overall_ok else "degraded",
        "timestamp": utc_now_iso(),
        "counts": {
            "participants": participants_count,
            "projects": projects_count,
            "artifacts": artifacts_count,
            "messages": messages_count,
            "memories": memories_count,
        },
        "persistence": {
            "journal_healthy": bool(journal_healthy),
            "checksum_ok": checksum_ok,
        },
    }
