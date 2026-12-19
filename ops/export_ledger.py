# Allow both `python -m ops.tool` and `python ops/tool.py` execution.
import sys
from pathlib import Path as _BootstrapPath
_PROJECT_ROOT = str(_BootstrapPath(__file__).resolve().parent.parent)
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import argparse
import json
from pathlib import Path

from ring_core.export_markdown import render_memory_ledger_markdown


def main() -> None:
    parser = argparse.ArgumentParser(description="Export room memory ledger to Markdown")
    parser.add_argument("--room", default="main-ring")
    parser.add_argument("--out", default=None)
    args = parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    state_file = root / "ring_state.json"
    memories = []
    if state_file.exists():
        data = json.loads(state_file.read_text(encoding="utf-8"))
        memories = [m for m in (data.get("memories") or []) if m.get("room_id") == args.room]
    md = render_memory_ledger_markdown(args.room, memories)
    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(md, encoding="utf-8")
        print(f"Wrote ledger: {out_path}")
    else:
        print(md)


if __name__ == "__main__":
    main()
