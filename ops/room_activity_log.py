# Allow both `python -m ops.tool` and `python ops/tool.py` execution.
import sys
from pathlib import Path as _BootstrapPath
_PROJECT_ROOT = str(_BootstrapPath(__file__).resolve().parent.parent)
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import argparse
import json
from pathlib import Path


from ring_core.room_activity import recent_room_events


def main() -> None:
    parser = argparse.ArgumentParser(description="Show recent message and memory events in a room")
    parser.add_argument("--room", default="main-ring")
    parser.add_argument("--limit", type=int, default=20)
    args = parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    state_file = root / "ring_state.json"
    data = json.loads(state_file.read_text(encoding="utf-8")) if state_file.exists() else {}
    events = recent_room_events(
        data.get("messages") or [],
        data.get("memories") or [],
        room_id=args.room,
        limit=args.limit,
    )
    print(json.dumps(events, indent=2))


if __name__ == "__main__":
    main()
