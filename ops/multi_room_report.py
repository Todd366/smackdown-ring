# Allow both `python -m ops.tool` and `python ops/tool.py` execution.
import sys
from pathlib import Path as _BootstrapPath
_PROJECT_ROOT = str(_BootstrapPath(__file__).resolve().parent.parent)
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import argparse
import json
from pathlib import Path


from ring_core.room_stats_multi import multi_room_stats


def main() -> None:
    parser = argparse.ArgumentParser(description="Compare metrics across rooms")
    parser.add_argument("--rooms", nargs="+", default=["main-ring"])
    args = parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    state_file = root / "ring_state.json"
    data = json.loads(state_file.read_text(encoding="utf-8")) if state_file.exists() else {}
    stats = multi_room_stats(args.rooms, data.get("memories") or [], data.get("messages") or [])
    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()
