from pathlib import Path


def list_workspace_files(workspace_path: Path) -> list[dict]:
    root = workspace_path.resolve()
    if not root.is_dir():
        return []
    entries: list[dict] = []
    for p in sorted(root.rglob("*")):
        if not p.is_file():
            continue
        try:
            p.resolve().relative_to(root)
        except ValueError:
            continue
        entries.append(
            {
                "rel_path": str(p.relative_to(root)),
                "size_bytes": p.stat().st_size,
            }
        )
    return entries


def preview_text_file(file_path: Path, max_chars: int = 2000) -> str:
    target = file_path.resolve()
    if not target.is_file():
        return ""
    raw = target.read_bytes()[: max_chars * 2]
    text = raw.decode("utf-8", errors="replace")
    return text[:max_chars]
