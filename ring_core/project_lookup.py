def get_project_record(projects: dict[str, dict], project_id: str) -> dict | None:
    pid = (project_id or "").strip()
    if not pid or pid not in projects:
        return None
    rec = dict(projects[pid])
    rec.setdefault("project_id", pid)
    return rec
