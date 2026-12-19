# Allow both `python -m ops.tool` and `python ops/tool.py` execution.
import sys
from pathlib import Path as _BootstrapPath
_PROJECT_ROOT = str(_BootstrapPath(__file__).resolve().parent.parent)
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import argparse
import json
from pathlib import Path


from ring_core.project_lookup import get_project_record


def main() -> None:
    parser = argparse.ArgumentParser(description="Show details for one project")
    parser.add_argument("--id", required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    state_file = root / "ring_state.json"
    projects = {}
    if state_file.exists():
        data = json.loads(state_file.read_text(encoding="utf-8"))
        projects = data.get("projects") or {}
    print(json.dumps(get_project_record(projects, args.id), indent=2))


if __name__ == "__main__":
    main()
