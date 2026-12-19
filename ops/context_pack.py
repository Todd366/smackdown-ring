# Allow both `python -m ops.tool` and `python ops/tool.py` execution.
import sys
from pathlib import Path as _BootstrapPath
_PROJECT_ROOT = str(_BootstrapPath(__file__).resolve().parent.parent)
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import argparse
import json
from pathlib import Path


from ring_core.memory_context_pack import assemble_context_pack


def main() -> None:
    parser = argparse.ArgumentParser(description="Assemble a pinned + recent context pack for a room")
    parser.add_argument("--room", default="main-ring")
    parser.add_argument("--max-pinned", type=int, default=15)
    parser.add_argument("--max-recent", type=int, default=15)
    args = parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    state_file = root / "ring_state.json"
    memories = []
    if state_file.exists():
        data = json.loads(state_file.read_text(encoding="utf-8"))
        memories = data.get("memories") or []
    pack = assemble_context_pack(args.room, memories, max_pinned=args.max_pinned, max_recent=args.max_recent)
    print(json.dumps(pack, indent=2))


if __name__ == "__main__":
    main()
