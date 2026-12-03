import json
from pathlib import Path
import sys

from ring_core.schema_check import validate_state_envelope


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    state_file = root / "ring_state.json"
    if not state_file.exists():
        print(json.dumps({"valid": False, "reason": "ring_state.json missing"}, indent=2))
        sys.exit(1)
    data = json.loads(state_file.read_text(encoding="utf-8"))
    ok, errors = validate_state_envelope(data)
    print(json.dumps({"valid": ok, "errors": errors}, indent=2))
    if not ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
