from collections import Counter


def summarize_artifacts(artifacts: dict[str, dict]) -> dict:
    by_uploader: Counter[str] = Counter()
    by_project: Counter[str] = Counter()
    total_bytes = 0
    for _, art in artifacts.items():
        total_bytes += int(art.get("size_bytes") or 0)
        by_uploader[str(art.get("uploaded_by") or "unknown")] += 1
        proj = art.get("project_id") or "__unassigned__"
        by_project[str(proj)] += 1
    return {
        "count": len(artifacts),
        "total_bytes": total_bytes,
        "by_uploader": dict(by_uploader),
        "by_project": dict(by_project),
    }
