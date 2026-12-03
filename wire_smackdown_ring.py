from datetime import datetime, timezone
from pathlib import Path
import py_compile
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent

WIRING_MARKER_START = "# === SMACKDOWN_RING_CORE_WIRING_START ==="
WIRING_MARKER_END = "# === SMACKDOWN_RING_CORE_WIRING_END ==="

APP_WIRING_BLOCK = f"""{WIRING_MARKER_START}
def _safe_import_ring_core():
    loaded = {{}}
    specs = [
        ("ring_core.memory_recent_by_kind_and_room", "recent_memories_filtered"),
        ("ring_core.memory_recent_pinned", "recent_pinned_memories"),
        ("ring_core.memory_recent_rules", "recent_rules"),
        ("ring_core.memory_recent_decisions", "recent_decisions"),
        ("ring_core.memory_recent_checkpoints", "recent_checkpoints"),
        ("ring_core.memory_recent_outcomes", "recent_challenge_outcomes"),
        ("ring_core.memory_recent_facts", "recent_facts"),
        ("ring_core.room_overview", "summarize_room"),
        ("ring_core.state_counts", "collection_sizes"),
        ("ring_core.relay_payload_check", "validate_relay_payload"),
        ("ring_core.relay_batch_builder", "build_relay_batch"),
        ("ring_core.session_handoff_card", "build_handoff_card"),
        ("ring_core.handoff_markdown", "render_handoff_markdown"),
        ("ring_core.journal_replay_check", "inspect_journal_replay_readiness"),
        ("ring_core.slug_helper", "to_safe_slug"),
        ("ring_core.text_snippet", "make_snippet"),
    ]
    for mod_name, attr_name in specs:
        try:
            mod = __import__(mod_name, fromlist=[attr_name])
            loaded[attr_name] = getattr(mod, attr_name, None)
        except Exception:
            loaded[attr_name] = None
    return loaded


RING_HELPERS = _safe_import_ring_core()


def build_ring_overview(state: dict | None, room_id: str = "main-ring", limit: int = 10) -> dict:
    snap = state if isinstance(state, dict) else {{}}
    memories = snap.get("memories") or []
    messages = snap.get("messages") or []
    projects = snap.get("projects") or {{}}

    sizes_fn = RING_HELPERS.get("collection_sizes")
    room_fn = RING_HELPERS.get("summarize_room")
    pins_fn = RING_HELPERS.get("recent_pinned_memories")
    rules_fn = RING_HELPERS.get("recent_rules")
    decs_fn = RING_HELPERS.get("recent_decisions")
    cps_fn = RING_HELPERS.get("recent_checkpoints")
    outs_fn = RING_HELPERS.get("recent_challenge_outcomes")
    facts_fn = RING_HELPERS.get("recent_facts")

    counts = sizes_fn(snap) if callable(sizes_fn) else {{
        "participants": len(snap.get("participants") or {{}}),
        "projects": len(projects),
        "artifacts": len(snap.get("artifacts") or {{}}),
        "messages": len(messages),
        "memories": len(memories),
    }}
    room_summary = room_fn(room_id, memories, messages, projects) if callable(room_fn) else {{"room_id": room_id}}

    return {{
        "room_id": room_id,
        "counts": counts,
        "room": room_summary,
        "pinned": pins_fn(memories, room_id=room_id, limit=limit) if callable(pins_fn) else [],
        "rules": rules_fn(memories, room_id=room_id, limit=limit) if callable(rules_fn) else [],
        "decisions": decs_fn(memories, room_id=room_id, limit=limit) if callable(decs_fn) else [],
        "checkpoints": cps_fn(memories, room_id=room_id, limit=limit) if callable(cps_fn) else [],
        "challenge_outcomes": outs_fn(memories, room_id=room_id, limit=limit) if callable(outs_fn) else [],
        "facts": facts_fn(memories, room_id=room_id, limit=limit) if callable(facts_fn) else [],
    }}


def compose_room_handoff(
    state: dict | None,
    room_id: str,
    from_agent: str,
    to_agent: str,
    note: str,
) -> dict:
    overview = build_ring_overview(state, room_id=room_id, limit=10)
    pinned_count = len(overview.get("pinned") or [])
    card_fn = RING_HELPERS.get("build_handoff_card")
    md_fn = RING_HELPERS.get("render_handoff_markdown")

    card = card_fn(room_id, from_agent, to_agent, pinned_count, note) if callable(card_fn) else {{
        "room_id": room_id,
        "from_agent": from_agent,
        "to_agent": to_agent,
        "pinned_count": pinned_count,
        "note": note,
    }}
    if isinstance(card, dict):
        card.setdefault("to", to_agent)
        card.setdefault("from", from_agent)
        card.setdefault("room_id", room_id)
        card.setdefault("note", note)
    sep = chr(10) * 2
    fallback_md = "# Handoff to " + to_agent + " (" + room_id + ")" + sep + note
    raw_md = md_fn(card) if callable(md_fn) else fallback_md
    extra = sep + "To: " + to_agent + " | Note: " + note
    markdown = (raw_md + extra) if to_agent not in raw_md else raw_md
    return {{"card": card, "markdown": markdown, "overview": overview}}

{WIRING_MARKER_END}
"""

RELAY_CLI_WIRING_BLOCK = f"""{WIRING_MARKER_START}
def _safe_import_relay_helpers():
    loaded = {{}}
    specs = [
        ("ring_core.relay_payload_check", "validate_relay_payload"),
        ("ring_core.relay_batch_builder", "build_relay_batch"),
        ("ring_core.relay_target_names", "resolve_target_names"),
        ("ring_core.relay_target_validator", "filter_valid_targets"),
        ("ring_core.memory_recent_pinned", "recent_pinned_memories"),
        ("ring_core.memory_recent_by_kind_and_room", "recent_memories_filtered"),
        ("ring_core.text_snippet", "make_snippet"),
    ]
    for mod_name, attr_name in specs:
        try:
            mod = __import__(mod_name, fromlist=[attr_name])
            loaded[attr_name] = getattr(mod, attr_name, None)
        except Exception:
            loaded[attr_name] = None
    return loaded


RELAY_HELPERS = _safe_import_relay_helpers()


def prepare_relay_dispatch(
    room_id: str,
    source_id: str,
    targets: list[str],
    content: str,
    participants: dict[str, dict] | None = None,
    known_ids: set[str] | None = None,
) -> dict:
    val_fn = RELAY_HELPERS.get("validate_relay_payload")
    batch_fn = RELAY_HELPERS.get("build_relay_batch")
    names_fn = RELAY_HELPERS.get("resolve_target_names")
    filter_fn = RELAY_HELPERS.get("filter_valid_targets")
    snip_fn = RELAY_HELPERS.get("make_snippet")

    payload = {{"room_id": room_id, "source_id": source_id, "content": content}}
    ok, reason = val_fn(payload) if callable(val_fn) else (bool(str(content).strip()), "ok")
    if not ok:
        return {{"ok": False, "error": reason, "batch": None, "invalid_targets": list(targets or [])}}

    clean_targets = list(targets or [])
    invalid_targets: list[str] = []
    if callable(filter_fn):
        clean_targets, invalid_targets = filter_fn(clean_targets, known_ids=known_ids)

    batch = batch_fn(room_id, source_id, clean_targets, content) if callable(batch_fn) else {{
        "room_id": room_id,
        "source_id": source_id,
        "targets": clean_targets,
        "target_count": len(clean_targets),
        "content": content,
    }}
    resolved_names = names_fn(clean_targets, participants or {{}}) if callable(names_fn) else clean_targets
    preview = snip_fn(content, max_len=120) if callable(snip_fn) else str(content)[:120]

    return {{
        "ok": True,
        "error": None,
        "batch": batch,
        "resolved_targets": resolved_names,
        "invalid_targets": invalid_targets,
        "preview": preview,
    }}
{WIRING_MARKER_END}
"""

INTEGRATION_TEST = """import unittest

import app
import relay_cli


class TestSmackdownWiringIntegration(unittest.TestCase):
    def test_app_overview_and_handoff_wiring(self) -> None:
        state = {
            "participants": {"SYS-A": {"name": "Alpha", "mode": "local"}},
            "projects": {"p1": {"title": "BSTM", "room_id": "main-ring"}},
            "artifacts": {},
            "messages": [{"room_id": "main-ring", "content": "Boot OK"}],
            "memories": [
                {"memory_id": "m1", "kind": "rule", "room_id": "main-ring", "pinned": True, "summary": "Zero API keys"},
                {"memory_id": "m2", "kind": "decision", "room_id": "main-ring", "summary": "Atomic JSONL + SHA-256"},
            ],
        }
        ov = app.build_ring_overview(state, room_id="main-ring", limit=5)
        self.assertEqual(ov["room_id"], "main-ring")
        self.assertEqual(len(ov["pinned"]), 1)
        self.assertEqual(len(ov["rules"]), 1)
        self.assertEqual(len(ov["decisions"]), 1)

        handoff = app.compose_room_handoff(state, "main-ring", "SYS-A", "SYS-B", "Continue wiring")
        self.assertEqual(handoff["card"]["to_agent"], "SYS-B")
        self.assertIn("SYS-B", handoff["markdown"])

    def test_relay_cli_dispatch_wiring(self) -> None:
        res = relay_cli.prepare_relay_dispatch(
            room_id="main-ring",
            source_id="SYS-A",
            targets=["SYS-B", "UNKNOWN"],
            content="Sync state across local ring",
            participants={"SYS-B": {"name": "Beta", "mode": "local"}},
            known_ids={"SYS-A", "SYS-B"},
        )
        self.assertTrue(res["ok"])
        self.assertEqual(res["batch"]["targets"], ["SYS-B"])
        self.assertEqual(res["invalid_targets"], ["UNKNOWN"])
        self.assertEqual(res["resolved_targets"], ["Beta"])


if __name__ == "__main__":
    unittest.main()
"""


def _upsert_wired_block(file_path: Path, block: str, default_header: str) -> str:
    if file_path.exists():
        original = file_path.read_text(encoding="utf-8")
    else:
        original = default_header

    if WIRING_MARKER_START in original and WIRING_MARKER_END in original:
        start_idx = original.index(WIRING_MARKER_START)
        end_idx = original.index(WIRING_MARKER_END) + len(WIRING_MARKER_END)
        updated = original[:start_idx] + block.strip() + original[end_idx:]
    else:
        sep = "\n\n" if original and not original.endswith("\n\n") else ""
        if original and not original.endswith("\n"):
            sep = "\n\n"
        updated = original + sep + block.strip() + "\n"

    file_path.write_text(updated, encoding="utf-8")
    return updated


def main() -> None:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    backup_dir = ROOT / ".wire_backups" / stamp
    backup_dir.mkdir(parents=True, exist_ok=True)

    targets = ["app.py", "relay_cli.py"]
    backed_up: dict[str, Path] = {}
    for name in targets:
        p = ROOT / name
        if p.exists():
            b = backup_dir / name
            shutil.copy2(p, b)
            backed_up[name] = b

    try:
        _upsert_wired_block(
            ROOT / "app.py",
            APP_WIRING_BLOCK,
            '"""Smackdown Ring application entry & core memory/handoff helpers."""\n',
        )
        _upsert_wired_block(
            ROOT / "relay_cli.py",
            RELAY_CLI_WIRING_BLOCK,
            '"""Smackdown Ring relay CLI dispatch helpers."""\n',
        )

        test_path = ROOT / "test_wiring_integration.py"
        test_path.write_text(INTEGRATION_TEST, encoding="utf-8")

        for py_file in sorted(ROOT.rglob("*.py")):
            if ".wire_backups" in py_file.parts or ".venv" in py_file.parts:
                continue
            py_compile.compile(str(py_file), doraise=True)

        proc = subprocess.run([sys.executable, "-m", "unittest", "discover", "-v"], cwd=ROOT)
        if proc.returncode != 0:
            raise RuntimeError(f"unittest failed with exit code {proc.returncode}")

        print(f"WIRED SUCCESSFULLY (backup saved at {backup_dir.relative_to(ROOT)})")
    except Exception as exc:
        for name, b_path in backed_up.items():
            shutil.copy2(b_path, ROOT / name)
        print(f"WIRING FAILED AND ROLLED BACK: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
