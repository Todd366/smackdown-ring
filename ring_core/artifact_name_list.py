def list_artifact_filenames(artifacts: dict[str, dict]) -> list[str]:
    names: list[str] = []
    for _, rec in artifacts.items():
        if not isinstance(rec, dict):
            continue
        fname = str(rec.get("filename") or "").strip()
        if fname:
            names.append(fname)
    return sorted(names)
