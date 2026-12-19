import os


def inspect_ring_environment() -> dict:
    keys = (
        "RING_HOST",
        "RING_PORT",
        "RING_MAX_UPLOAD_BYTES",
        "RING_BACKUP_KEEP",
        "RING_ADMIN_TOKEN",
        "RING_REQUIRE_ACTIVE_AUTHOR",
        "RING_REQUIRE_PARTICIPANT_KEYS",
    )
    return {
        k: ("<set>" if k == "RING_ADMIN_TOKEN" and os.environ.get(k) else os.environ.get(k))
        for k in keys
    }
