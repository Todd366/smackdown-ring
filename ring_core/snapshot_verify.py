import hashlib
import json
from pathlib import Path


def verify_snapshot_file(snap_path: Path) -> dict:
    target = snap_path.resolve()
    if not target.is_file():
        return {"file": str(target), "exists": False, "valid_json": False, "sha256": None}
    raw = target.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    valid_json = False
    keys: list[str] = []
    try:
        parsed = json.loads(raw.decode("utf-8"))
        if isinstance(parsed, dict):
            valid_json = True
            keys = sorted(str(k) for k in parsed.keys())
    except (UnicodeDecodeError, json.JSONDecodeError):
        valid_json = False
    return {
        "file": str(target),
        "exists": True,
        "size_bytes": len(raw),
        "sha256": digest,
        "valid_json": valid_json,
        "top_level_keys": keys,
    }
