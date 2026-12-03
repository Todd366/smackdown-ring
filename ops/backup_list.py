import json
from pathlib import Path


from ring_core.backup_inventory import list_backup_snapshots


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    print(json.dumps(list_backup_snapshots(root / "backups"), indent=2))


if __name__ == "__main__":
    main()
