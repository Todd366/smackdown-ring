import json
from pathlib import Path


from ring_core.room_message_counts import message_counts_by_room


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    state_file = root / "ring_state.json"
    messages = []
    if state_file.exists():
        data = json.loads(state_file.read_text(encoding="utf-8"))
        messages = data.get("messages") or []
    print(json.dumps(message_counts_by_room(messages), indent=2))


if __name__ == "__main__":
    main()
