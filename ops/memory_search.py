# Allow both `python -m ops.tool` and `python ops/tool.py` execution.
import sys
from pathlib import Path as _BootstrapPath
_PROJECT_ROOT = str(_BootstrapPath(__file__).resolve().parent.parent)
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import argparse
import json
from pathlib import Path


from ring_core.memory_search_advanced import query_memories_filtered


def main() -> None:
    parser = argparse.ArgumentParser(description="Filter stored memories by author, kind, or room")
    parser.add_argument("--author", default=None)
    parser.add_argument("--kind", default=None)
    parser.add_argument("--room", default=None)
    parser.add_argument("--include-superseded", action="store_true")
    args = parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    state_file = root / "ring_state.json"
    memories = []
    if state_file.exists():
        data = json.loads(state_file.read_text(encoding="utf-8"))
        memories = data.get("memories") or []
    hits = query_memories_filtered(
        memories,
        author_id=args.author,
        kind=args.kind,
        room_id=args.room,
        include_superseded=args.include_superseded,
    )
    print(json.dumps(hits, indent=2))


if __name__ == "__main__":
    main()
