import json
from pathlib import Path


def inspect_journal_replay_readiness(journal_path: Path) -> dict:
    if not journal_path.exists():
        return {"exists": False, "parseable_lines": 0, "corrupt_lines": 0, "ready": False}
    ok_lines = 0
    bad_lines = 0
    for line in journal_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            json.loads(line)
            ok_lines += 1
        except json.JSONDecodeError:
            bad_lines += 1
    return {
        "exists": True,
        "parseable_lines": ok_lines,
        "corrupt_lines": bad_lines,
        "ready": (bad_lines == 0),
    }
