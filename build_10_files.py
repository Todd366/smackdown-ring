import hashlib
import json
import os
from pathlib import Path
import py_compile
import subprocess
import sys
from typing import Optional

ROOT = Path(__file__).resolve().parent

FILES: dict[str, str] = {
    "ring_core/config.py": '''from dataclasses import dataclass
import os
from pathlib import Path


@dataclass(frozen=True)
class RingConfig:
    base_dir: Path
    host: str
    port: int
    max_upload_bytes: int
    backup_keep: int
    admin_token: str
    require_active_author: bool

    @classmethod
    def from_env(cls, base_dir: Optional[Path] = None) -> "RingConfig":
        root = (base_dir or Path(__file__).resolve().parent.parent).resolve()
        return cls(
            base_dir=root,
            host=os.environ.get("RING_HOST", "0.0.0.0"),
            port=int(os.environ.get("RING_PORT", "8000")),
            max_upload_bytes=int(os.environ.get("RING_MAX_UPLOAD_BYTES", str(10 * 1024 * 1024))),
            backup_keep=max(1, int(os.environ.get("RING_BACKUP_KEEP", "10"))),
            admin_token=os.environ.get("RING_ADMIN_TOKEN", "").strip(),
            require_active_author=os.environ.get("RING_REQUIRE_ACTIVE_AUTHOR", "0").strip().lower()
            in ("1", "true", "yes"),
        )
''',

    "ring_core/memory_query.py": '''from collections import Counter
from typing import Optional


def search_memories(
    memories: list[dict],
    query: str = "",
    room_id: Optional[str] = None,
    thread_id: Optional[str] = None,
    kind: Optional[str] = None,
    tag: Optional[str] = None,
    pinned_only: bool = False,
    active_only: bool = True,
) -> list[dict]:
    q = (query or "").strip().lower()
    results: list[dict] = []
    for m in memories:
        if room_id and m.get("room_id") != room_id:
            continue
        if thread_id and m.get("thread_id") != thread_id:
            continue
        if kind and m.get("kind") != kind:
            continue
        if pinned_only and not m.get("pinned"):
            continue
        if active_only and m.get("superseded_by_id"):
            continue
        tags = [str(t).lower() for t in (m.get("tags") or [])]
        if tag and tag.strip().lower() not in tags:
            continue
        if q:
            haystack = " ".join(
                [
                    str(m.get("summary", "")),
                    str(m.get("author_id", "")),
                    str(m.get("kind", "")),
                    " ".join(tags),
                ]
            ).lower()
            if q not in haystack:
                continue
        results.append(dict(m))
    return results


def memory_stats(memories: list[dict]) -> dict:
    by_kind = Counter(m.get("kind", "unknown") for m in memories)
    by_room = Counter(m.get("room_id", "main-ring") for m in memories)
    pinned_count = sum(1 for m in memories if m.get("pinned"))
    superseded_count = sum(1 for m in memories if m.get("superseded_by_id"))
    compacted_count = sum(1 for m in memories if m.get("compacted_into_id"))
    return {
        "total": len(memories),
        "pinned": pinned_count,
        "superseded": superseded_count,
        "compacted": compacted_count,
        "by_kind": dict(by_kind),
        "by_room": dict(by_room),
    }
''',

    "ring_core/audit.py": '''import hashlib
import json
from pathlib import Path
from typing import Optional


def sha256_file(path: Path) -> Optional[str]:
    if not path.is_file():
        return None
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def tail_journal(journal_path: Path, limit: int = 25, event_type: Optional[str] = None) -> list[dict]:
    if not journal_path.exists():
        return []
    safe_limit = max(1, min(int(limit), 500))
    events: list[dict] = []
    for line in journal_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            evt = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event_type and evt.get("event_type") != event_type:
            continue
        events.append(evt)
    return events[-safe_limit:]


def persistence_health_report(base_dir: Path) -> dict:
    root = base_dir.resolve()
    state_file = root / "ring_state.json"
    checksum_file = root / "ring_state.sha256"
    journal_file = root / "ring_journal.jsonl"
    backups_dir = root / "backups"

    state_digest = sha256_file(state_file)
    expected_digest = None
    checksum_ok = None
    if checksum_file.exists():
        parts = checksum_file.read_text(encoding="utf-8").strip().split()
        if parts:
            expected_digest = parts[0]
            checksum_ok = (state_digest == expected_digest) if state_digest else False

    backups = sorted(backups_dir.glob("ring_state_*.json")) if backups_dir.exists() else []
    return {
        "state_exists": state_file.exists(),
        "state_sha256": state_digest,
        "checksum_file_exists": checksum_file.exists(),
        "checksum_ok": checksum_ok,
        "journal_exists": journal_file.exists(),
        "journal_size_bytes": journal_file.stat().st_size if journal_file.exists() else 0,
        "backup_count": len(backups),
        "latest_backup": backups[-1].name if backups else None,
    }
''',

    "ring_core/relay_formatter.py": '''def format_relay_markdown(packet_dict: dict) -> str:
    target = packet_dict.get("target_participant_id", "TARGET")
    room = packet_dict.get("room_id", "main-ring")
    msg_id = packet_dict.get("ring_message_id", "")
    payload = packet_dict.get("payload_text", "")
    memories = packet_dict.get("included_memories") or []
    artifacts = packet_dict.get("attached_artifacts") or []
    untrusted = packet_dict.get("untrusted_external_content", True)

    lines = [
        f"## Smackdown Ring Relay -> `{target}`",
        f"- **Room**: `{room}` | **Message**: `{msg_id}` | **Untrusted External**: `{untrusted}`",
        "",
        "### Message Payload",
        "```text",
        payload,
        "```",
    ]
    if memories:
        lines.append("### Included Memory Anchors")
        for m in memories:
            lines.append(f"- **[{m.get('kind', 'fact')}]** {m.get('summary', '')}")
    if artifacts:
        lines.append("### Attached Artifacts")
        for a in artifacts:
            lines.append(f"- `{a.get('artifact_id')}`: {a.get('filename')} ({a.get('size_bytes', 0)} bytes)")
    return "\\n".join(lines)
''',

    "ring_core/workspace_ops.py": '''from pathlib import Path


def list_workspace_files(workspace_path: Path) -> list[dict]:
    root = workspace_path.resolve()
    if not root.is_dir():
        return []
    entries: list[dict] = []
    for p in sorted(root.rglob("*")):
        if not p.is_file():
            continue
        try:
            p.resolve().relative_to(root)
        except ValueError:
            continue
        entries.append(
            {
                "rel_path": str(p.relative_to(root)),
                "size_bytes": p.stat().st_size,
            }
        )
    return entries


def preview_text_file(file_path: Path, max_chars: int = 2000) -> str:
    target = file_path.resolve()
    if not target.is_file():
        return ""
    raw = target.read_bytes()[: max_chars * 2]
    text = raw.decode("utf-8", errors="replace")
    return text[:max_chars]
''',

    "ops/start_ring.sh": '''#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [ -f ".venv/bin/activate" ]; then
  # shellcheck disable=SC1091
  . ".venv/bin/activate"
fi
export RING_HOST="${RING_HOST:-0.0.0.0}"
export RING_PORT="${RING_PORT:-8000}"
exec python app.py
''',

    "ops/verify_ring.sh": '''#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [ -f ".venv/bin/activate" ]; then
  # shellcheck disable=SC1091
  . ".venv/bin/activate"
fi
python -m py_compile ring_core/*.py app.py relay_cli.py test_smackdown_ring.py test_extensions.py ops/export_bundle.py
python -m unittest discover -v
echo "VERIFY_RING_OK"
''',

    "ops/export_bundle.py": '''import argparse
from datetime import datetime, timezone
from pathlib import Path
import zipfile

SKIP_DIRS = {".venv", "__pycache__", ".git", "exports"}


def create_bundle(base_dir: Path, out_dir: Optional[Path] = None) -> Path:
    root = base_dir.resolve()
    dest_dir = (out_dir or (root / "exports")).resolve()
    dest_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    bundle_path = dest_dir / f"smackdown-ring-bundle-{stamp}.zip"

    with zipfile.ZipFile(bundle_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(root.rglob("*")):
            if not p.is_file():
                continue
            rel = p.relative_to(root)
            if any(part in SKIP_DIRS for part in rel.parts):
                continue
            zf.write(p, arcname=str(Path("smackdown-ring") / rel))
    return bundle_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Export Smackdown Ring bundle")
    parser.add_argument("--out-dir", default=None)
    args = parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    out = Path(args.out_dir) if args.out_dir else None
    created = create_bundle(root, out)
    print(f"Bundle written: {created} ({created.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
''',

    "docs/ARCHITECTURE.md": '''# Smackdown Ring Architecture

## Core Principles
- **Zero External API Keys**: Operates locally over HTTP (`ThreadingHTTPServer`) with manual/browser/CLI relay packets.
- **Multi-Layer Persistence**:
  - `ring_journal.jsonl`: Append-only event log of state mutations.
  - `ring_state.json` + `ring_state.sha256`: Atomic state snapshot with SHA-256 verification.
  - `backups/`: Rolling state snapshots for fast recovery.
- **Durable Memory Vault**: Supports typed entries (`fact`, `decision`, `rule`, `checkpoint`, `challenge_outcome`), pinning, supersession, compaction, and session bootstrap briefings.
''',

    "test_extensions.py": '''from pathlib import Path
import tempfile
import unittest

from ops.export_bundle import create_bundle
from ring_core.audit import persistence_health_report, sha256_file, tail_journal
from ring_core.config import RingConfig
from ring_core.memory_query import memory_stats, search_memories
from ring_core.relay_formatter import format_relay_markdown
from ring_core.workspace_ops import list_workspace_files, preview_text_file


class TestSmackdownExtensions(unittest.TestCase):
    def test_config_memory_audit_relay_workspace_and_bundle(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cfg = RingConfig.from_env(base_dir=root)
            self.assertEqual(cfg.port, 8000)

            mems = [
                {
                    "memory_id": "mem-1",
                    "author_id": "SYS-A",
                    "kind": "decision",
                    "summary": "Keep stdlib HTTP server for Termux reliability",
                    "room_id": "main-ring",
                    "tags": ["termux", "core"],
                    "pinned": True,
                },
                {
                    "memory_id": "mem-2",
                    "author_id": "SYS-B",
                    "kind": "fact",
                    "summary": "Superseded note",
                    "room_id": "main-ring",
                    "tags": ["old"],
                    "pinned": False,
                    "superseded_by_id": "mem-3",
                },
            ]
            found = search_memories(mems, query="termux", pinned_only=True)
            self.assertEqual(len(found), 1)
            stats = memory_stats(mems)
            self.assertEqual(stats["total"], 2)
            self.assertEqual(stats["pinned"], 1)

            jpath = root / "ring_journal.jsonl"
            jpath.write_text('{"event_type":"test","recorded_at":"2026-12-03T00:00:00Z"}\\n', encoding="utf-8")
            self.assertEqual(len(tail_journal(jpath, limit=5)), 1)
            self.assertIsNotNone(sha256_file(jpath))
            rep = persistence_health_report(root)
            self.assertTrue(rep["journal_exists"])

            md = format_relay_markdown(
                {
                    "target_participant_id": "SYS-B",
                    "room_id": "main-ring",
                    "ring_message_id": "msg-1",
                    "payload_text": "hello",
                    "included_memories": found,
                }
            )
            self.assertIn("SYS-B", md)

            ws = root / "ws"
            ws.mkdir()
            (ws / "note.txt").write_text("hello workspace", encoding="utf-8")
            self.assertEqual(len(list_workspace_files(ws)), 1)
            self.assertEqual(preview_text_file(ws / "note.txt"), "hello workspace")

            bundle = create_bundle(root, out_dir=root / "exports")
            self.assertTrue(bundle.exists())


if __name__ == "__main__":
    unittest.main()
''',
}


def main() -> None:
    created: list[str] = []
    for rel, content in FILES.items():
        target = ROOT / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        created.append(rel)

    for rel in created:
        if rel.endswith(".py"):
            py_compile.compile(str(ROOT / rel), doraise=True)

    for sh in ("ops/start_ring.sh", "ops/verify_ring.sh"):
        sh_path = ROOT / sh
        if sh_path.exists():
            os.chmod(sh_path, 0o755)

    print(f"WROTE & COMPILED {len(created)} FILES:")
    for item in created:
        print(f"  - {item}")

    proc = subprocess.run([sys.executable, "-m", "unittest", "discover", "-v"], cwd=ROOT)
    if proc.returncode != 0:
        sys.exit(proc.returncode)


if __name__ == "__main__":
    main()
