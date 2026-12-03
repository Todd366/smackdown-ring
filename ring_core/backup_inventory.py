from pathlib import Path


def list_backup_snapshots(backups_dir: Path) -> list[dict]:
    if not backups_dir.exists():
        return []
    rows: list[dict] = []
    for p in sorted(backups_dir.glob("ring_state_*.json")):
        try:
            size = p.stat().st_size
        except OSError:
            size = 0
        rows.append({"name": p.name, "path": str(p.resolve()), "size_bytes": size})
    return rows
