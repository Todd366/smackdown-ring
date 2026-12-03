import json
from pathlib import Path


def append_cli_audit(log_path: Path, command_name: str, target_url: str, status: str) -> None:
    log_path.parent.mkdir(parents=True, exist_ok=True)
    entry = {
        "command": command_name,
        "target_url": target_url,
        "status": status,
    }
    with log_path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
