from pathlib import Path
import py_compile
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
script = ROOT / "wire_smackdown_ring.py"
text = script.read_text(encoding="utf-8")

fn_start = text.index("def compose_room_handoff(")
fn_end = text.index("{WIRING_MARKER_END}", fn_start)

lines = [
    "def compose_room_handoff(",
    "    state: dict | None,",
    "    room_id: str,",
    "    from_agent: str,",
    "    to_agent: str,",
    "    note: str,",
    ") -> dict:",
    "    overview = build_ring_overview(state, room_id=room_id, limit=10)",
    '    pinned_count = len(overview.get("pinned") or [])',
    '    card_fn = RING_HELPERS.get("build_handoff_card")',
    '    md_fn = RING_HELPERS.get("render_handoff_markdown")',
    "",
    "    card = card_fn(room_id, from_agent, to_agent, pinned_count, note) if callable(card_fn) else {{",
    '        "room_id": room_id,',
    '        "from_agent": from_agent,',
    '        "to_agent": to_agent,',
    '        "pinned_count": pinned_count,',
    '        "note": note,',
    "    }}",
    "    if isinstance(card, dict):",
    '        card.setdefault("to", to_agent)',
    '        card.setdefault("from", from_agent)',
    '        card.setdefault("room_id", room_id)',
    '        card.setdefault("note", note)',
    "    sep = chr(10) * 2",
    '    fallback_md = "# Handoff to " + to_agent + " (" + room_id + ")" + sep + note',
    "    raw_md = md_fn(card) if callable(md_fn) else fallback_md",
    '    extra = sep + "To: " + to_agent + " | Note: " + note',
    "    markdown = (raw_md + extra) if to_agent not in raw_md else raw_md",
    '    return {{"card": card, "markdown": markdown, "overview": overview}}',
    "",
    "",
]

script.write_text(text[:fn_start] + "\n".join(lines) + text[fn_end:], encoding="utf-8")
py_compile.compile(str(script), doraise=True)

proc = subprocess.run([sys.executable, str(script)], cwd=ROOT)
if proc.returncode != 0:
    sys.exit(proc.returncode)
