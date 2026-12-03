import argparse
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
