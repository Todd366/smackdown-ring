def build_project_overview(projects: dict[str, dict], artifacts: dict[str, dict]) -> list[dict]:
    art_by_proj: dict[str, int] = {}
    for _, art in artifacts.items():
        pid = art.get("project_id")
        if pid:
            art_by_proj[pid] = art_by_proj.get(pid, 0) + 1
    rows: list[dict] = []
    for pid, proj in sorted(projects.items()):
        rows.append({
            "project_id": pid,
            "title": proj.get("title"),
            "owner_id": proj.get("owner_id"),
            "room_id": proj.get("room_id", "main-ring"),
            "artifact_count": art_by_proj.get(pid, 0),
            "workspace_path": proj.get("workspace_path"),
        })
    return rows
