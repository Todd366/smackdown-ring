import json
from pathlib import Path


def compact_journal_file(journal_path: Path, out_path: Path) -> dict:
    if not journal_path.exists():
        return {"source_exists": False, "kept_events": 0, "malformed_skipped": 0}
    kept = []
    skipped = 0
    for line in journal_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            skipped += 1
            continue
        if isinstance(obj, dict) and "event_type" in obj:
            kept.append(json.dumps(obj, ensure_ascii=False))
        else:
            skipped += 1
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(("\n".join(kept) + "\n") if kept else "", encoding="utf-8")
    return {"source_exists": True, "kept_events": len(kept), "malformed_skipped": skipped}
