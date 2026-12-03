import json
from pathlib import Path


from ring_core.state_keys_check import inspect_state_structure


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    state_file = root / "ring_state.json"
    data = json.loads(state_file.read_text(encoding="utf-8")) if state_file.exists() else {}
    print(json.dumps(inspect_state_structure(data), indent=2))


if __name__ == "__main__":
    main()
