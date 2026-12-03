import os
from pathlib import Path
import py_compile
import subprocess
import sys

ROOT = Path(__file__).resolve().parent

FILES: dict[str, str] = {
    "ring_core/challenges.py": '''from dataclasses import dataclass
from typing import Optional

from ring_core.models import utc_now_iso, validate_identifier, validate_non_empty_text


@dataclass
class ChallengeRecord:
    challenge_id: str
    challenger_id: str
    defender_id: str
    topic: str
    room_id: str = "main-ring"
    thread_id: Optional[str] = None
    status: str = "open"
    verdict: Optional[str] = None
    created_at: str = ""
    resolved_at: Optional[str] = None

    def __post_init__(self) -> None:
        self.challenge_id = validate_identifier(self.challenge_id, "challenge_id")
        self.challenger_id = validate_identifier(self.challenger_id, "challenger_id")
        self.defender_id = validate_identifier(self.defender_id, "defender_id")
        self.topic = validate_non_empty_text(self.topic, "topic", 2000)
        self.room_id = validate_identifier(self.room_id, "room_id")
        if self.thread_id:
            self.thread_id = validate_identifier(self.thread_id, "thread_id")
        if not self.created_at:
            self.created_at = utc_now_iso()

    def resolve(self, verdict: str, status: str = "resolved") -> dict:
        self.verdict = validate_non_empty_text(verdict, "verdict", 4000)
        self.status = validate_identifier(status, "status")
        self.resolved_at = utc_now_iso()
        return self.to_dict()

    def to_dict(self) -> dict:
        return {
            "challenge_id": self.challenge_id,
            "challenger_id": self.challenger_id,
            "defender_id": self.defender_id,
            "topic": self.topic,
            "room_id": self.room_id,
            "thread_id": self.thread_id,
            "status": self.status,
            "verdict": self.verdict,
            "created_at": self.created_at,
            "resolved_at": self.resolved_at,
        }
''',

    "ring_core/handoff.py": '''from typing import Optional

from ring_core.models import utc_now_iso


def build_handoff_pack(
    room_id: str,
    target_system: str,
    memories: list[dict],
    messages: list[dict],
    artifacts: list[dict],
    max_memories: int = 25,
    max_messages: int = 15,
) -> dict:
    pinned = [m for m in memories if m.get("pinned") and not m.get("superseded_by_id")]
    active_mems = [m for m in memories if not m.get("superseded_by_id")][-max_memories:]
    recent_msgs = messages[-max_messages:]
    recent_arts = artifacts[-10:]

    sections: list[str] = [
        f"# SESSION HANDOFF -> {target_system} (Room: {room_id})",
        f"Generated: {utc_now_iso()}",
        f"Counts: {len(active_mems)} active memories ({len(pinned)} pinned), "
        f"{len(recent_msgs)} recent messages, {len(recent_arts)} artifacts",
        "",
        "## Pinned Invariants & Decisions",
    ]
    if pinned:
        for p in pinned:
            sections.append(f"- [{p.get('kind', 'fact')}] {p.get('summary', '')}")
    else:
        sections.append("- None pinned yet.")

    sections.append("")
    sections.append("## Recent Ring Messages")
    if recent_msgs:
        for msg in recent_msgs:
            author = msg.get("author_id", "unknown")
            content = str(msg.get("content", "")).replace("\\n", " ")[:300]
            sections.append(f"- **{author}**: {content}")
    else:
        sections.append("- No recent messages.")

    sections.append("")
    sections.append("## Available Artifacts")
    if recent_arts:
        for art in recent_arts:
            sections.append(
                f"- `{art.get('artifact_id')}` ({art.get('filename')}, sha256=`{str(art.get('sha256', ''))[:12]}`)"
            )
    else:
        sections.append("- No artifacts attached.")

    return {
        "room_id": room_id,
        "target_system": target_system,
        "pinned_count": len(pinned),
        "active_memory_count": len(active_mems),
        "message_count": len(recent_msgs),
        "artifact_count": len(recent_arts),
        "handoff_markdown": "\\n".join(sections),
        "generated_at": utc_now_iso(),
    }
''',

    "ring_core/retention.py": '''import json
from pathlib import Path
from typing import Optional

from ring_core.models import utc_now_iso


def archive_old_messages(
    messages: list[dict],
    keep_recent: int = 200,
    archive_path: Optional[Path] = None,
) -> tuple[list[dict], int]:
    safe_keep = max(0, int(keep_recent))
    if len(messages) <= safe_keep:
        return list(messages), 0
    overflow = messages[: len(messages) - safe_keep]
    retained = list(messages[len(messages) - safe_keep :])
    if archive_path is not None:
        archive_path.parent.mkdir(parents=True, exist_ok=True)
        record = {
            "archived_at": utc_now_iso(),
            "archived_count": len(overflow),
            "messages": overflow,
        }
        with archive_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(record, ensure_ascii=False) + "\\n")
    return retained, len(overflow)
''',

    "ring_core/memory_graph.py": '''from typing import Optional


def build_memory_lineage(memories: list[dict], memory_id: str) -> dict:
    by_id = {m.get("memory_id"): m for m in memories if m.get("memory_id")}
    target = by_id.get(memory_id)
    if not target:
        return {"found": False, "memory_id": memory_id, "ancestors": [], "descendants": []}

    ancestors: list[dict] = []
    cur = target
    seen_up = {memory_id}
    while cur.get("supersedes_id"):
        parent_id = cur["supersedes_id"]
        if parent_id in seen_up or parent_id not in by_id:
            break
        seen_up.add(parent_id)
        parent = by_id[parent_id]
        ancestors.append(parent)
        cur = parent

    descendants: list[dict] = []
    cur_id = memory_id
    seen_down = {memory_id}
    while True:
        nxt = next(
            (m for m in memories if m.get("supersedes_id") == cur_id and m.get("memory_id") not in seen_down),
            None,
        )
        if not nxt:
            break
        nxt_id = nxt["memory_id"]
        seen_down.add(nxt_id)
        descendants.append(nxt)
        cur_id = nxt_id

    return {
        "found": True,
        "memory_id": memory_id,
        "entry": target,
        "ancestors": list(reversed(ancestors)),
        "descendants": descendants,
    }


def filter_active_head_memories(memories: list[dict], room_id: Optional[str] = None) -> list[dict]:
    out: list[dict] = []
    for m in memories:
        if room_id and m.get("room_id") != room_id:
            continue
        if m.get("superseded_by_id"):
            continue
        out.append(dict(m))
    return out
''',

    "ring_core/consensus.py": '''from collections import Counter


def tally_positions(memories: list[dict], topic_tag: str) -> dict:
    tag = (topic_tag or "").strip().lower()
    matching = [
        m
        for m in memories
        if not m.get("superseded_by_id")
        and tag in [str(t).lower() for t in (m.get("tags") or [])]
    ]
    by_author = Counter(m.get("author_id", "unknown") for m in matching)
    by_kind = Counter(m.get("kind", "fact") for m in matching)
    return {
        "topic_tag": tag,
        "active_entries": len(matching),
        "distinct_authors": len(by_author),
        "entries_by_author": dict(by_author),
        "entries_by_kind": dict(by_kind),
        "entries": matching,
    }
''',

    "ops/backup_snapshot.py": '''import argparse
import json
from pathlib import Path
import shutil
from datetime import datetime, timezone


def run_snapshot(base_dir: Path, label: str = "manual") -> dict:
    root = base_dir.resolve()
    snap_dir = root / "backups" / "snapshots"
    snap_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    dest = snap_dir / f"snap_{label}_{stamp}"
    dest.mkdir(parents=True, exist_ok=True)

    copied: list[str] = []
    for fname in ("ring_state.json", "ring_state.sha256", "ring_journal.jsonl"):
        src = root / fname
        if src.exists():
            shutil.copy2(src, dest / fname)
            copied.append(fname)

    manifest = {
        "created_at": datetime.now(timezone.utc).isoformat(),
        "label": label,
        "snapshot_dir": str(dest),
        "files": copied,
    }
    (dest / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description="Create an explicit Smackdown Ring snapshot")
    parser.add_argument("--label", default="manual")
    args = parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    print(json.dumps(run_snapshot(root, label=args.label), indent=2))


if __name__ == "__main__":
    main()
''',

    "ops/restore_snapshot.py": '''import argparse
import json
from pathlib import Path
import shutil


def restore_from_snapshot(base_dir: Path, snapshot_dir: Path) -> dict:
    root = base_dir.resolve()
    src_dir = snapshot_dir.resolve()
    if not src_dir.is_dir():
        raise FileNotFoundError(f"Snapshot directory not found: {src_dir}")

    restored: list[str] = []
    for fname in ("ring_state.json", "ring_state.sha256", "ring_journal.jsonl"):
        src = src_dir / fname
        if src.exists():
            shutil.copy2(src, root / fname)
            restored.append(fname)

    return {
        "restored_from": str(src_dir),
        "files_restored": restored,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Restore Smackdown Ring from a snapshot directory")
    parser.add_argument("--snapshot-dir", required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    print(json.dumps(restore_from_snapshot(root, Path(args.snapshot_dir)), indent=2))


if __name__ == "__main__":
    main()
''',

    "docs/MEMORY_PROTOCOL.md": '''# Smackdown Ring Persistent Memory Protocol

## Memory Entry Kinds
- `fact`: Verified observation or environment detail.
- `decision`: Agreed architectural or operational choice.
- `rule`: Standing invariant or safety rule across sessions.
- `checkpoint`: Compacted or milestone state summary.
- `challenge_outcome`: Resolution of a multi-system debate or challenge.

## Lifecycle Controls
- **Pinning**: High-priority entries injected into relay packets and session bootstrap briefings.
- **Supersession**: Replaces outdated entries with a newer revision while preserving lineage in the journal.
- **Compaction**: Summarizes unpinned entries into a milestone checkpoint.
''',

    "ops/status_report.py": '''import json
from pathlib import Path

from ring_core.audit import persistence_health_report
from ring_core.memory_query import memory_stats


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    state_file = root / "ring_state.json"
    memories: list[dict] = []
    counts = {"participants": 0, "projects": 0, "artifacts": 0, "messages": 0}
    if state_file.exists():
        data = json.loads(state_file.read_text(encoding="utf-8"))
        memories = data.get("memories") or []
        counts = {
            "participants": len(data.get("participants") or {}),
            "projects": len(data.get("projects") or {}),
            "artifacts": len(data.get("artifacts") or {}),
            "messages": len(data.get("messages") or []),
        }
    report = {
        "counts": counts,
        "memory_stats": memory_stats(memories),
        "persistence": persistence_health_report(root),
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
''',

    "test_batch2.py": '''from pathlib import Path
import tempfile
import unittest

from ops.backup_snapshot import run_snapshot
from ops.restore_snapshot import restore_from_snapshot
from ring_core.challenges import ChallengeRecord
from ring_core.consensus import tally_positions
from ring_core.handoff import build_handoff_pack
from ring_core.memory_graph import build_memory_lineage, filter_active_head_memories
from ring_core.retention import archive_old_messages


class TestSmackdownBatch2(unittest.TestCase):
    def test_challenges_handoff_retention_lineage_consensus_and_snapshots(self) -> None:
        ch = ChallengeRecord(
            challenge_id="chl-001",
            challenger_id="SYS-A",
            defender_id="SYS-B",
            topic="Memory persistence under crash",
        )
        resolved = ch.resolve("Journal + SHA-256 snapshot + rolling backups verified")
        self.assertEqual(resolved["status"], "resolved")

        mems = [
            {
                "memory_id": "mem-1",
                "author_id": "SYS-A",
                "kind": "decision",
                "summary": "v1 rule",
                "room_id": "main-ring",
                "tags": ["memory"],
                "pinned": False,
                "superseded_by_id": "mem-2",
            },
            {
                "memory_id": "mem-2",
                "author_id": "SYS-B",
                "kind": "rule",
                "summary": "v2 pinned rule",
                "room_id": "main-ring",
                "tags": ["memory"],
                "pinned": True,
            },
        ]
        lineage = build_memory_lineage(mems, "mem-1")
        self.assertTrue(lineage["found"])
        self.assertEqual(len(lineage["descendants"]), 1)

        heads = filter_active_head_memories(mems, room_id="main-ring")
        self.assertEqual(len(heads), 1)
        self.assertEqual(heads[0]["memory_id"], "mem-2")

        tally = tally_positions(mems, "memory")
        self.assertEqual(tally["active_entries"], 1)

        msgs = [{"author_id": "SYS-A", "content": f"msg-{i}"} for i in range(5)]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            kept, archived = archive_old_messages(
                msgs, keep_recent=2, archive_path=root / "archive.jsonl"
            )
            self.assertEqual(len(kept), 2)
            self.assertEqual(archived, 3)

            pack = build_handoff_pack("main-ring", "SYS-C", mems, kept, [])
            self.assertIn("SESSION HANDOFF -> SYS-C", pack["handoff_markdown"])

            (root / "ring_state.json").write_text('{"memories":[]}', encoding="utf-8")
            (root / "ring_state.sha256").write_text("abc  ring_state.json\n", encoding="utf-8")
            (root / "ring_journal.jsonl").write_text('{"event_type":"init"}\n', encoding="utf-8")
            snap = run_snapshot(root, label="test")
            (root / "ring_state.json").write_text("corrupt", encoding="utf-8")
            restored = restore_from_snapshot(root, Path(snap["snapshot_dir"]))
            self.assertIn("ring_state.json", restored["files_restored"])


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

    print(f"WROTE & COMPILED {len(created)} FILES (BATCH 2):")
    for item in created:
        print(f"  - {item}")

    proc = subprocess.run([sys.executable, "-m", "unittest", "discover", "-v"], cwd=ROOT)
    if proc.returncode != 0:
        sys.exit(proc.returncode)


if __name__ == "__main__":
    main()
