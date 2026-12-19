# Allow both `python -m ops.tool` and `python ops/tool.py` execution.
import sys
from pathlib import Path as _BootstrapPath
_PROJECT_ROOT = str(_BootstrapPath(__file__).resolve().parent.parent)
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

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
