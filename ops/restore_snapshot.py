import argparse
import json
from pathlib import Path
import shutil


def restore_from_snapshot(base_dir: Path, snapshot_dir: Path) -> dict:
    root = base_dir.resolve()
    src_dir = snapshot_dir.resolve()
    if not src_dir.is_dir():
        raise FileNotFoundError(f"Snapshot directory not found: {src_dir}")

    restored: list[str] = []
    for fname in ("ring_state.json", "ring_state.sha256", "ring_journal.jsonl"):
        src = src_dir / fname
        if src.exists():
            shutil.copy2(src, root / fname)
            restored.append(fname)

    return {
        "restored_from": str(src_dir),
        "files_restored": restored,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Restore Smackdown Ring from a snapshot directory")
    parser.add_argument("--snapshot-dir", required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    print(json.dumps(restore_from_snapshot(root, Path(args.snapshot_dir)), indent=2))


if __name__ == "__main__":
    main()
