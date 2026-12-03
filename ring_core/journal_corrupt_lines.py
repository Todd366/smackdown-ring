import json
from pathlib import Path


def find_corrupt_journal_lines(journal_path: Path) -> list[dict]:
    if not journal_path.exists():
        return []
    bad: list[dict] = []
    for idx, line in enumerate(journal_path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            json.loads(line)
        except json.JSONDecodeError as exc:
            bad.append({"line_number": idx, "error": str(exc)})
    return bad
