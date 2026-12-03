import argparse
import json
from pathlib import Path


from ring_core.memory_tags import top_tags


def main() -> None:
    parser = argparse.ArgumentParser(description="Show top memory tags")
    parser.add_argument("--limit", type=int, default=15)
    args = parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    state_file = root / "ring_state.json"
    memories = []
    if state_file.exists():
        data = json.loads(state_file.read_text(encoding="utf-8"))
        memories = data.get("memories") or []
    print(json.dumps(top_tags(memories, limit=args.limit), indent=2))


if __name__ == "__main__":
    main()
