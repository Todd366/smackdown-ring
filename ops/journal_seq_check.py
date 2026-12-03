import json
from pathlib import Path


from ring_core.journal_sequence import verify_monotonic_journal_ids


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    jpath = root / "ring_journal.jsonl"
    events = []
    if jpath.exists():
        for line in jpath.read_text(encoding="utf-8").splitlines():
            if line.strip():
                try:
                    events.append(json.loads(line))
                except json.JSONDecodeError:
                    pass
    print(json.dumps(verify_monotonic_journal_ids(events), indent=2))


if __name__ == "__main__":
    main()
