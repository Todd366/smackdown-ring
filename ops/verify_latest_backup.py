import json
from pathlib import Path


from ring_core.snapshot_verify import verify_snapshot_file


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    backups_dir = root / "backups"
    snaps = sorted(backups_dir.glob("ring_state_*.json")) if backups_dir.exists() else []
    if not snaps:
        print(json.dumps({"found": False, "message": "No rolling backups found"}, indent=2))
        return
    print(json.dumps(verify_snapshot_file(snaps[-1]), indent=2))


if __name__ == "__main__":
    main()
