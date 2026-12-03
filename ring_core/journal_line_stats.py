from pathlib import Path


def journal_file_metrics(journal_path: Path) -> dict:
    if not journal_path.exists():
        return {"exists": False, "size_bytes": 0, "non_empty_lines": 0}
    raw = journal_path.read_text(encoding="utf-8")
    lines = [ln for ln in raw.splitlines() if ln.strip()]
    return {
        "exists": True,
        "size_bytes": len(raw.encode("utf-8")),
        "non_empty_lines": len(lines),
    }
