import hashlib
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
