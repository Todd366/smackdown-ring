from ring_core.models import utc_now_iso


def render_memory_ledger_markdown(room_id: str, memories: list[dict]) -> str:
    lines = [
        f"# Smackdown Ring Memory Ledger — `{room_id}`",
        f"Exported: {utc_now_iso()}",
        "",
    ]
    for m in memories:
        pin_badge = " [PINNED]" if m.get("pinned") else ""
        sup_badge = f" [SUPERSEDED by {m.get('superseded_by_id')}]" if m.get("superseded_by_id") else ""
        lines.append(f"- **`{m.get('memory_id')}`** `[{m.get('kind')}]`{pin_badge}{sup_badge} ({m.get('author_id')}): {m.get('summary')}")
    return "\n".join(lines)
