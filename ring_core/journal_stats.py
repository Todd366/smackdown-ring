from collections import Counter
import json
from pathlib import Path


def summarize_journal_events(journal_path: Path) -> dict:
    if not journal_path.exists():
        return {"exists": False, "total_lines": 0, "valid_events": 0, "by_type": {}}
    counts: Counter[str] = Counter()
    total_lines = 0
    valid = 0
    for line in journal_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        total_lines += 1
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(obj, dict) and obj.get("event_type"):
            valid += 1
            counts[str(obj["event_type"])] += 1
    return {
        "exists": True,
        "total_lines": total_lines,
        "valid_events": valid,
        "by_type": dict(counts),
    }
