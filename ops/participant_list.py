# Allow both `python -m ops.tool` and `python ops/tool.py` execution.
import sys
from pathlib import Path as _BootstrapPath
_PROJECT_ROOT = str(_BootstrapPath(__file__).resolve().parent.parent)
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import argparse
import json
from pathlib import Path


from ring_core.participant_filter import filter_participants


def main() -> None:
    parser = argparse.ArgumentParser(description="List registered Smackdown Ring participants")
    parser.add_argument("--status", default=None)
    parser.add_argument("--mode", default=None)
    args = parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    state_file = root / "ring_state.json"
    participants = {}
    if state_file.exists():
        data = json.loads(state_file.read_text(encoding="utf-8"))
        participants = data.get("participants") or {}
    print(json.dumps(filter_participants(participants, status=args.status, connection_mode=args.mode), indent=2))


if __name__ == "__main__":
    main()
