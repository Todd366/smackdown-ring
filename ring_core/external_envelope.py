"""Full-system handoff and validation contract for external AI agents."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any


REQUIRED_FIELDS = ("room_id", "from_agent", "to_agent", "policy_ack", "message")


def validate_external_agent_envelope(envelope: dict[str, Any] | None) -> dict[str, Any]:
    if not isinstance(envelope, dict):
        return {"ok": False, "errors": ["envelope must be a dict"], "missing": list(REQUIRED_FIELDS)}

    missing = [
        field for field in REQUIRED_FIELDS
        if not str(envelope.get(field) or "").strip()
    ]
    errors = [f"missing or empty field: {field}" for field in missing]

    policy_ack = envelope.get("policy_ack")
    if policy_ack is False:
        errors.append("policy_ack cannot be False")

    return {
        "ok": len(errors) == 0,
        "errors": errors,
        "missing": missing,
    }


def build_external_agent_envelope(
    room_id: str,
    from_agent: str,
    to_agent: str,
    message: str,
    *,
    policy_ack: str | bool = "acknowledged-full-system-boundaries",
    boundaries: list[str] | None = None,
    overview: dict[str, Any] | None = None,
    handoff: dict[str, Any] | None = None,
    metadata: dict[str, Any] | None = None,
) -> dict[str, Any]:
    active_boundaries = list(boundaries) if boundaries is not None else [
        "Preserve room_id, sender/recipient attribution, and pinned memory context.",
        "Respect local state/journal integrity and explicit policy boundaries.",
        "Do not fabricate state or claim actions outside the provided snapshot.",
    ]
    ov = overview if isinstance(overview, dict) else {}
    ho = handoff if isinstance(handoff, dict) else {}

    payload: dict[str, Any] = {
        "protocol": "smackdown-ring-envelope/v1",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "room_id": room_id,
        "from_agent": from_agent,
        "to_agent": to_agent,
        "policy_ack": policy_ack,
        "message": message,
        "system_boundaries": active_boundaries,
        "context": {
            "pinned_count": len(ov.get("pinned") or []),
            "recent_count": len(ov.get("recent") or []),
            "handoff_markdown": ho.get("markdown") or "",
        },
        "metadata": dict(metadata) if isinstance(metadata, dict) else {},
    }
    check = validate_external_agent_envelope(payload)
    payload["validation"] = check
    return payload
