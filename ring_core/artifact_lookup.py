def find_artifacts_by_filename(artifacts: dict[str, dict], filename_substr: str) -> list[dict]:
    needle = (filename_substr or "").strip().lower()
    if not needle:
        return []
    matches: list[dict] = []
    for aid, rec in sorted(artifacts.items()):
        fname = str(rec.get("filename") or "").lower()
        if needle in fname:
            item = dict(rec)
            item.setdefault("artifact_id", aid)
            matches.append(item)
    return matches
