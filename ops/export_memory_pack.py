# Allow both `python -m ops.tool` and `python ops/tool.py` execution.
import sys
from pathlib import Path as _BootstrapPath
_PROJECT_ROOT = str(_BootstrapPath(__file__).resolve().parent.parent)
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import argparse
import json
from pathlib import Path

from ring_core.portability import export_memory_pack, write_pack_file


def main() -> None:
    parser = argparse.ArgumentParser(description="Export portable Smackdown Ring memory pack")
    parser.add_argument("--room", default=None)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    state_file = root / "ring_state.json"
    memories = []
    if state_file.exists():
        data = json.loads(state_file.read_text(encoding="utf-8"))
        memories = data.get("memories") or []
    pack = export_memory_pack(memories, room_id=args.room)
    out_file = write_pack_file(Path(args.out), pack)
    print(f"Exported {pack['count']} memories to {out_file}")


if __name__ == "__main__":
    main()
