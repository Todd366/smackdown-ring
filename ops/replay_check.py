# Allow both `python -m ops.tool` and `python ops/tool.py` execution.
import sys
from pathlib import Path as _BootstrapPath
_PROJECT_ROOT = str(_BootstrapPath(__file__).resolve().parent.parent)
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import json
from pathlib import Path


from ring_core.journal_replay_check import inspect_journal_replay_readiness


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    print(json.dumps(inspect_journal_replay_readiness(root / "ring_journal.jsonl"), indent=2))


if __name__ == "__main__":
    main()
