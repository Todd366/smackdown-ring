# Allow both `python -m ops.tool` and `python ops/tool.py` execution.
import sys
from pathlib import Path as _BootstrapPath
_PROJECT_ROOT = str(_BootstrapPath(__file__).resolve().parent.parent)
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import argparse
import json
from pathlib import Path


from ring_core.memory_aging import partition_memories_by_pin_and_age


def main() -> None:
    parser = argparse.ArgumentParser(description="Report pinned, recent, and aged unpinned memories")
    parser.add_argument("--limit", type=int, default=20)
    args = parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    state_file = root / "ring_state.json"
    memories = []
    if state_file.exists():
        data = json.loads(state_file.read_text(encoding="utf-8"))
        memories = data.get("memories") or []
    part = partition_memories_by_pin_and_age(memories, recent_unpinned_limit=args.limit)
    print(json.dumps({
        "pinned_count": len(part["pinned"]),
        "recent_unpinned_count": len(part["recent_unpinned"]),
        "aged_unpinned_count": part["aged_count"],
    }, indent=2))


if __name__ == "__main__":
    main()
