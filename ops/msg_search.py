# Allow both `python -m ops.tool` and `python ops/tool.py` execution.
import sys
from pathlib import Path as _BootstrapPath
_PROJECT_ROOT = str(_BootstrapPath(__file__).resolve().parent.parent)
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import argparse
import json
from pathlib import Path


from ring_core.message_search import search_messages


def main() -> None:
    parser = argparse.ArgumentParser(description="Search room messages by keyword")
    parser.add_argument("--keyword", required=True)
    parser.add_argument("--room", default=None)
    args = parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    state_file = root / "ring_state.json"
    messages = []
    if state_file.exists():
        data = json.loads(state_file.read_text(encoding="utf-8"))
        messages = data.get("messages") or []
    print(json.dumps(search_messages(messages, args.keyword, room_id=args.room), indent=2))


if __name__ == "__main__":
    main()
