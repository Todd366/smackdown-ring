import json
from pathlib import Path

from ring_core.integrity_check import verify_artifacts_on_disk


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    state_file = root / "ring_state.json"
    artifacts = {}
    if state_file.exists():
        data = json.loads(state_file.read_text(encoding="utf-8"))
        artifacts = data.get("artifacts") or {}
    print(json.dumps(verify_artifacts_on_disk(artifacts), indent=2))


if __name__ == "__main__":
    main()
