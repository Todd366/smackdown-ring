import json
from pathlib import Path


from ring_core.artifact_stats_by_ext import artifact_extensions_summary


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    state_file = root / "ring_state.json"
    artifacts = {}
    if state_file.exists():
        data = json.loads(state_file.read_text(encoding="utf-8"))
        artifacts = data.get("artifacts") or {}
    print(json.dumps(artifact_extensions_summary(artifacts), indent=2))


if __name__ == "__main__":
    main()
