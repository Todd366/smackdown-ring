import argparse
import json
from pathlib import Path


from ring_core.artifact_lookup import find_artifacts_by_filename


def main() -> None:
    parser = argparse.ArgumentParser(description="Search stored artifacts by filename substring")
    parser.add_argument("--query", required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    state_file = root / "ring_state.json"
    artifacts = {}
    if state_file.exists():
        data = json.loads(state_file.read_text(encoding="utf-8"))
        artifacts = data.get("artifacts") or {}
    print(json.dumps(find_artifacts_by_filename(artifacts, args.query), indent=2))


if __name__ == "__main__":
    main()
