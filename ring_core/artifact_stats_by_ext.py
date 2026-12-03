from collections import Counter


def artifact_extensions_summary(artifacts: dict[str, dict]) -> dict[str, int]:
    counts: Counter[str] = Counter()
    for _, rec in artifacts.items():
        fname = str(rec.get("filename") or "")
        ext = fname.rsplit(".", 1)[-1].lower() if "." in fname else "none"
        counts[ext] += 1
    return dict(counts)
