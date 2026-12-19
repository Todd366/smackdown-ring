# Allow both `python -m ops.tool` and `python ops/tool.py` execution.
import sys
from pathlib import Path as _BootstrapPath
_PROJECT_ROOT = str(_BootstrapPath(__file__).resolve().parent.parent)
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import json
from pathlib import Path


from ring_core.room_registry import discover_rooms


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    state_file = root / "ring_state.json"
    data = json.loads(state_file.read_text(encoding="utf-8")) if state_file.exists() else {}
    rooms = discover_rooms(
        data.get("messages") or [],
        data.get("memories") or [],
        list((data.get("projects") or {}).values()),
    )
    print(json.dumps(rooms, indent=2))


if __name__ == "__main__":
    main()
