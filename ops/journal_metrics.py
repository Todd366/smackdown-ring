import json
from pathlib import Path


from ring_core.journal_line_stats import journal_file_metrics


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    print(json.dumps(journal_file_metrics(root / "ring_journal.jsonl"), indent=2))


if __name__ == "__main__":
    main()
