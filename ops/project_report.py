import json
from pathlib import Path


from ring_core.project_summary import build_project_overview


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    state_file = root / "ring_state.json"
    projects = {}
    artifacts = {}
    if state_file.exists():
        data = json.loads(state_file.read_text(encoding="utf-8"))
        projects = data.get("projects") or {}
        artifacts = data.get("artifacts") or {}
    print(json.dumps(build_project_overview(projects, artifacts), indent=2))


if __name__ == "__main__":
    main()
