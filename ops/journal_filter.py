# Allow both `python -m ops.tool` and `python ops/tool.py` execution.
import sys
from pathlib import Path as _BootstrapPath
_PROJECT_ROOT = str(_BootstrapPath(__file__).resolve().parent.parent)
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import argparse
import json
from pathlib import Path


from ring_core.journal_event_filter import filter_journal_events


def main() -> None:
    parser = argparse.ArgumentParser(description="Filter journal events by event_type")
    parser.add_argument("--type", default=None)
    parser.add_argument("--limit", type=int, default=50)
    args = parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    jpath = root / "ring_journal.jsonl"
    events = []
    if jpath.exists():
        for line in jpath.read_text(encoding="utf-8").splitlines():
            if line.strip():
                try:
                    events.append(json.loads(line))
                except json.JSONDecodeError:
                    pass
    print(json.dumps(filter_journal_events(events, event_type=args.type, limit=args.limit), indent=2))


if __name__ == "__main__":
    main()
