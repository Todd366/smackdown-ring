# Allow both `python -m ops.tool` and `python ops/tool.py` execution.
import sys
from pathlib import Path as _BootstrapPath
_PROJECT_ROOT = str(_BootstrapPath(__file__).resolve().parent.parent)
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import argparse
import json
from pathlib import Path


from ring_core.session_resume import build_resume_packet


def main() -> None:
    parser = argparse.ArgumentParser(description="Build a session resume packet for a room")
    parser.add_argument("--room", default="main-ring")
    parser.add_argument("--label", default="session-resume")
    args = parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    state_file = root / "ring_state.json"
    data = json.loads(state_file.read_text(encoding="utf-8")) if state_file.exists() else {}
    active = [m for m in (data.get("memories") or []) if not m.get("superseded_by_id") and m.get("room_id") == args.room]
    msgs = [m for m in (data.get("messages") or []) if m.get("room_id") == args.room]
    print(json.dumps(build_resume_packet(args.room, args.label, active, msgs), indent=2))


if __name__ == "__main__":
    main()
