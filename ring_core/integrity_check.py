import hashlib
from pathlib import Path


def verify_artifacts_on_disk(artifacts: dict[str, dict]) -> dict:
    checked = 0
    missing = []
    mismatched = []
    for aid, art in artifacts.items():
        checked += 1
        raw_path = art.get("stored_path")
        if not raw_path:
            missing.append(aid)
            continue
        fp = Path(raw_path)
        if not fp.is_file():
            missing.append(aid)
            continue
        expected = art.get("sha256")
        if expected:
            actual = hashlib.sha256(fp.read_bytes()).hexdigest()
            if actual != expected:
                mismatched.append(aid)
    return {
        "checked": checked,
        "missing_count": len(missing),
        "mismatched_count": len(mismatched),
        "missing": missing,
        "mismatched": mismatched,
        "healthy": (len(missing) == 0 and len(mismatched) == 0),
    }
