def get_artifact_record(artifacts: dict[str, dict], artifact_id: str) -> dict | None:
    aid = (artifact_id or "").strip()
    if not aid or aid not in artifacts:
        return None
    rec = dict(artifacts[aid])
    rec.setdefault("artifact_id", aid)
    return rec
