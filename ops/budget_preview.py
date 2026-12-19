# Allow both `python -m ops.tool` and `python ops/tool.py` execution.
import sys
from pathlib import Path as _BootstrapPath
_PROJECT_ROOT = str(_BootstrapPath(__file__).resolve().parent.parent)
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import argparse
import json
from pathlib import Path


from ring_core.context_budget import fit_memories_to_char_budget


def main() -> None:
    parser = argparse.ArgumentParser(description="Preview memories fitting a character budget")
    parser.add_argument("--max-chars", type=int, default=2000)
    args = parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    state_file = root / "ring_state.json"
    memories = []
    if state_file.exists():
        data = json.loads(state_file.read_text(encoding="utf-8"))
        memories = data.get("memories") or []
    fitted = fit_memories_to_char_budget(memories, max_chars=args.max_chars)
    print(json.dumps({"selected_count": len(fitted), "memories": fitted}, indent=2))


if __name__ == "__main__":
    main()
