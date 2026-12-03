import json
from pathlib import Path


from ring_core.memory_lineage_tree import build_supersession_map


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    state_file = root / "ring_state.json"
    memories = []
    if state_file.exists():
        data = json.loads(state_file.read_text(encoding="utf-8"))
        memories = data.get("memories") or []
    print(json.dumps(build_supersession_map(memories), indent=2))


if __name__ == "__main__":
    main()
