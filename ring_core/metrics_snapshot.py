from ring_core.models import utc_now_iso


def capture_metrics(state: dict) -> dict:
    memories = state.get("memories") or []
    messages = state.get("messages") or []
    participants = state.get("participants") or {}
    artifacts = state.get("artifacts") or {}
    projects = state.get("projects") or {}
    return {
        "captured_at": utc_now_iso(),
        "participants": len(participants),
        "projects": len(projects),
        "artifacts": len(artifacts),
        "messages": len(messages),
        "memories_total": len(memories),
        "memories_active": sum(1 for m in memories if not m.get("superseded_by_id")),
        "memories_pinned": sum(1 for m in memories if m.get("pinned") and not m.get("superseded_by_id")),
    }
