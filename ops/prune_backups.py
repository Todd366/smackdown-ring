import argparse
import json
from pathlib import Path


def prune_old_backups(backups_dir: Path, keep: int = 10) -> dict:
    safe_keep = max(1, int(keep))
    if not backups_dir.exists():
        return {"pruned": 0, "kept": 0}
    snaps = sorted(backups_dir.glob("ring_state_*.json"))
    if len(snaps) <= safe_keep:
        return {"pruned": 0, "kept": len(snaps)}
    to_remove = snaps[: len(snaps) - safe_keep]
    removed = 0
    for p in to_remove:
        try:
            p.unlink()
            removed += 1
        except OSError:
            pass
    return {"pruned": removed, "kept": len(snaps) - removed}


def main() -> None:
    parser = argparse.ArgumentParser(description="Prune old state backups")
    parser.add_argument("--keep", type=int, default=10)
    args = parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    print(json.dumps(prune_old_backups(root / "backups", keep=args.keep), indent=2))


if __name__ == "__main__":
    main()
