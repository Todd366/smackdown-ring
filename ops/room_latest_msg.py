import argparse
import json
from pathlib import Path


from ring_core.room_latest_message import latest_room_message


def main() -> None:
    parser = argparse.ArgumentParser(description="Show latest message in a room")
    parser.add_argument("--room", default="main-ring")
    args = parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    state_file = root / "ring_state.json"
    messages = []
    if state_file.exists():
        data = json.loads(state_file.read_text(encoding="utf-8"))
        messages = data.get("messages") or []
    print(json.dumps(latest_room_message(messages, args.room), indent=2))


if __name__ == "__main__":
    main()
