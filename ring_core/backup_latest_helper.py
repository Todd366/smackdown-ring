from pathlib import Path


def latest_backup_path(backups_dir: Path) -> Path | None:
    if not backups_dir.exists():
        return None
    snaps = sorted(backups_dir.glob("ring_state_*.json"))
    return snaps[-1] if snaps else None
