# Allow both `python -m ops.tool` and `python ops/tool.py` execution.
import sys
from pathlib import Path as _BootstrapPath
_PROJECT_ROOT = str(_BootstrapPath(__file__).resolve().parent.parent)
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import argparse
import json
from pathlib import Path


from ring_core.thread_digest import build_thread_digest


def main() -> None:
    parser = argparse.ArgumentParser(description="Show thread digest for a room and thread")
    parser.add_argument("--room", default="main-ring")
    parser.add_argument("--thread", required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    state_file = root / "ring_state.json"
    data = json.loads(state_file.read_text(encoding="utf-8")) if state_file.exists() else {}
    digest = build_thread_digest(
        room_id=args.room,
        thread_id=args.thread,
        messages=data.get("messages") or [],
        memories=data.get("memories") or [],
    )
    print(json.dumps(digest, indent=2))


if __name__ == "__main__":
    main()
