def render_handoff_markdown(pack: dict) -> str:
    if isinstance(pack.get("handoff_markdown"), str) and pack["handoff_markdown"].strip():
        return pack["handoff_markdown"]
    room = pack.get("room_id", "main-ring")
    target = pack.get("target_system", "NEXT-SYS")
    return f"# Handoff to {target} ({room})\n\nNo detailed briefing text was supplied."
