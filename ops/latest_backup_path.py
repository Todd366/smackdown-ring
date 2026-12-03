import json
from pathlib import Path


from ring_core.backup_latest_helper import latest_backup_path


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    latest = latest_backup_path(root / "backups")
    print(json.dumps({"latest_backup": str(latest.resolve()) if latest else None}, indent=2))


if __name__ == "__main__":
    main()
