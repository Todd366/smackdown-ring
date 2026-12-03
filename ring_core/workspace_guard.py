from pathlib import Path


def is_safe_workspace_path(base_dir: Path, candidate: Path) -> bool:
    root = base_dir.resolve()
    target = candidate.resolve()
    try:
        target.relative_to(root)
        return True
    except ValueError:
        return False
