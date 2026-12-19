# Allow both `python -m ops.tool` and `python ops/tool.py` execution.
import sys
from pathlib import Path as _BootstrapPath
_PROJECT_ROOT = str(_BootstrapPath(__file__).resolve().parent.parent)
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import argparse
import json
from pathlib import Path


from ring_core.room_overview import summarize_room


def main() -> None:
    parser = argparse.ArgumentParser(description="Summarize a single room")
    parser.add_argument("--room", default="main-ring")
    args = parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    state_file = root / "ring_state.json"
    data = json.loads(state_file.read_text(encoding="utf-8")) if state_file.exists() else {}
    summary = summarize_room(
        args.room,
        data.get("memories") or [],
        data.get("messages") or [],
        data.get("projects") or {},
    )
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
