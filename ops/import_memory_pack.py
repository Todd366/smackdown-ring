# Allow both `python -m ops.tool` and `python ops/tool.py` execution.
import sys
from pathlib import Path as _BootstrapPath
_PROJECT_ROOT = str(_BootstrapPath(__file__).resolve().parent.parent)
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import argparse
import json
from pathlib import Path

from ring_core.portability import merge_imported_memories


def main() -> None:
    parser = argparse.ArgumentParser(description="Merge a portable memory pack into ring_state.json")
    parser.add_argument("--pack", required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    state_file = root / "ring_state.json"
    pack_data = json.loads(Path(args.pack).read_text(encoding="utf-8"))
    if state_file.exists():
        state = json.loads(state_file.read_text(encoding="utf-8"))
    else:
        state = {"participants": {}, "projects": {}, "artifacts": {}, "messages": [], "memories": []}
    merged, added = merge_imported_memories(state.get("memories") or [], pack_data)
    state["memories"] = merged
    state_file.write_text(json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Merged pack: added={added}, total_memories={len(merged)}")


if __name__ == "__main__":
    main()
