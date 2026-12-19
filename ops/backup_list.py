# Allow both `python -m ops.tool` and `python ops/tool.py` execution.
import sys
from pathlib import Path as _BootstrapPath
_PROJECT_ROOT = str(_BootstrapPath(__file__).resolve().parent.parent)
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import json
from pathlib import Path


from ring_core.backup_inventory import list_backup_snapshots


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    print(json.dumps(list_backup_snapshots(root / "backups"), indent=2))


if __name__ == "__main__":
    main()
