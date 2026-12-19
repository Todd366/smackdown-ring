# Allow both `python -m ops.tool` and `python ops/tool.py` execution.
import sys
from pathlib import Path as _BootstrapPath
_PROJECT_ROOT = str(_BootstrapPath(__file__).resolve().parent.parent)
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import json
from pathlib import Path


from ring_core.conflict_detector import detect_duplicate_summaries
from ring_core.memory_resolver import resolve_memory_conflicts


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    state_file = root / "ring_state.json"
    memories = []
    if state_file.exists():
        data = json.loads(state_file.read_text(encoding="utf-8"))
        memories = data.get("memories") or []
    report = {
        "duplicate_summaries": detect_duplicate_summaries(memories),
        "multi_pinned_scan": resolve_memory_conflicts(memories),
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
