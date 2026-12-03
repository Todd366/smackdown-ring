import argparse
import json
from pathlib import Path


from ring_core.journal_compactor import compact_journal_file


def main() -> None:
    parser = argparse.ArgumentParser(description="Write a sanitized copy of ring_journal.jsonl")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    res = compact_journal_file(root / "ring_journal.jsonl", Path(args.out))
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
