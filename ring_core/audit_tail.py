import json
from pathlib import Path


def read_recent_journal_lines(journal_path: Path, limit: int = 25) -> list[dict]:
    safe_limit = max(1, int(limit))
    if not journal_path.exists():
        return []
    rows: list[dict] = []
    for line in journal_path.read_text(encoding="utf-8").splitlines()[-safe_limit:]:
        if not line.strip():
            continue
        try:
            obj = json.loads(line)
            if isinstance(obj, dict):
                rows.append(obj)
        except json.JSONDecodeError:
            continue
    return rows
