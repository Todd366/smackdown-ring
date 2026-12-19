# Allow both `python -m ops.tool` and `python ops/tool.py` execution.
import sys
from pathlib import Path as _BootstrapPath
_PROJECT_ROOT = str(_BootstrapPath(__file__).resolve().parent.parent)
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import argparse
import json
from pathlib import Path


from ring_core.checkpoint_builder import compose_checkpoint_summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Preview a room memory checkpoint summary")
    parser.add_argument("--room", default="main-ring")
    parser.add_argument("--thread", default=None)
    args = parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    state_file = root / "ring_state.json"
    data = json.loads(state_file.read_text(encoding="utf-8")) if state_file.exists() else {}
    summary = compose_checkpoint_summary(
        room_id=args.room,
        memories=data.get("memories") or [],
        thread_id=args.thread,
    )
    print(summary)


if __name__ == "__main__":
    main()
