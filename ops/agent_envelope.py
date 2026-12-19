from __future__ import annotations

# Allow both `python -m ops.tool` and `python ops/tool.py` execution.
import sys
from pathlib import Path as _BootstrapPath
_PROJECT_ROOT = str(_BootstrapPath(__file__).resolve().parent.parent)
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

"""Local CLI to build or validate full-system agent handoff envelopes."""


import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import app  # noqa: E402
from ring_core.external_envelope import (  # noqa: E402
    build_external_agent_envelope,
    validate_external_agent_envelope,
)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Smackdown Ring external agent envelope helper")
    sub = parser.add_subparsers(dest="command", required=True)

    build_p = sub.add_parser("build", help="Build a full-system handoff envelope from local state")
    build_p.add_argument("--room", default="main-ring")
    build_p.add_argument("--from-agent", required=True)
    build_p.add_argument("--to-agent", required=True)
    build_p.add_argument("--message", required=True)
    build_p.add_argument("--state-file", default="ring_state.json")

    val_p = sub.add_parser("validate", help="Validate a JSON envelope file or string")
    val_p.add_argument("--file")
    val_p.add_argument("--json", dest="raw_json")

    args = parser.parse_args(argv)

    if args.command == "build":
        state_path = ROOT / args.state_file
        state = json.loads(state_path.read_text(encoding="utf-8")) if state_path.exists() else {}
        overview = app.build_ring_overview(state, room_id=args.room, limit=10)
        handoff = app.compose_room_handoff(
            state, args.room, args.from_agent, args.to_agent, args.message
        )
        env = build_external_agent_envelope(
            room_id=args.room,
            from_agent=args.from_agent,
            to_agent=args.to_agent,
            message=args.message,
            overview=overview,
            handoff=handoff,
        )
        print(json.dumps(env, indent=2))
        return 0 if env["validation"]["ok"] else 1

    if args.command == "validate":
        if args.file:
            data = json.loads(Path(args.file).read_text(encoding="utf-8"))
        elif args.raw_json:
            data = json.loads(args.raw_json)
        else:
            data = json.loads(sys.stdin.read())
        res = validate_external_agent_envelope(data)
        print(json.dumps(res, indent=2))
        return 0 if res["ok"] else 1

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
