from ring_core.models import utc_now_iso


def build_continuity_anchor(room_id: str, agent_id: str, objective: str, pinned_summaries: list[str]) -> dict:
    return {
        "anchor_version": "1.0",
        "room_id": room_id,
        "agent_id": agent_id,
        "objective": objective.strip(),
        "pinned_count": len(pinned_summaries),
        "pinned_summaries": [str(s) for s in pinned_summaries],
        "created_at": utc_now_iso(),
    }
