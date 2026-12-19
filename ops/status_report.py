# Allow both `python -m ops.tool` and `python ops/tool.py` execution.
import sys
from pathlib import Path as _BootstrapPath
_PROJECT_ROOT = str(_BootstrapPath(__file__).resolve().parent.parent)
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import json
from pathlib import Path

from ring_core.audit import persistence_health_report
from ring_core.memory_query import memory_stats


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    state_file = root / "ring_state.json"
    memories: list[dict] = []
    counts = {"participants": 0, "projects": 0, "artifacts": 0, "messages": 0}
    if state_file.exists():
        data = json.loads(state_file.read_text(encoding="utf-8"))
        memories = data.get("memories") or []
        counts = {
            "participants": len(data.get("participants") or {}),
            "projects": len(data.get("projects") or {}),
            "artifacts": len(data.get("artifacts") or {}),
            "messages": len(data.get("messages") or []),
        }
    report = {
        "counts": counts,
        "memory_stats": memory_stats(memories),
        "persistence": persistence_health_report(root),
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
