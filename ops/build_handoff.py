# Allow both `python -m ops.tool` and `python ops/tool.py` execution.
import sys
from pathlib import Path as _BootstrapPath
_PROJECT_ROOT = str(_BootstrapPath(__file__).resolve().parent.parent)
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import argparse
import json
from pathlib import Path

from ring_core.handoff import build_handoff_pack


def main() -> None:
    parser = argparse.ArgumentParser(description="Build a multi-system handoff briefing")
    parser.add_argument("--room", default="main-ring")
    parser.add_argument("--target", default="SYS-NEXT")
    parser.add_argument("--out", default=None)
    args = parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    state_file = root / "ring_state.json"
    data = json.loads(state_file.read_text(encoding="utf-8")) if state_file.exists() else {}
    pack = build_handoff_pack(
        room_id=args.room,
        target_system=args.target,
        memories=data.get("memories") or [],
        messages=data.get("messages") or [],
        artifacts=list((data.get("artifacts") or {}).values()),
    )
    if args.out:
        out_p = Path(args.out)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(pack["handoff_markdown"], encoding="utf-8")
        print(f"Wrote handoff briefing to {out_p}")
    else:
        print(pack["handoff_markdown"])


if __name__ == "__main__":
    main()
