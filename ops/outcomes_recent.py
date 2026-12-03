import argparse
import json
from pathlib import Path


from ring_core.memory_recent_outcomes import recent_challenge_outcomes


def main() -> None:
    parser = argparse.ArgumentParser(description="Show recent active challenge_outcome memories")
    parser.add_argument("--room", default=None)
    parser.add_argument("--limit", type=int, default=10)
    args = parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    state_file = root / "ring_state.json"
    memories = []
    if state_file.exists():
        data = json.loads(state_file.read_text(encoding="utf-8"))
        memories = data.get("memories") or []
    print(json.dumps(recent_challenge_outcomes(memories, room_id=args.room, limit=args.limit), indent=2))


if __name__ == "__main__":
    main()
