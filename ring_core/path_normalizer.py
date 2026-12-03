from pathlib import Path


def normalize_rel_path(rel_path: str) -> str:
    p = Path(rel_path.replace("\\", "/"))
    parts = [part for part in p.parts if part not in ("", ".")]
    return "/".join(parts)
