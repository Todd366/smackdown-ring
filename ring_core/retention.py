import json
from pathlib import Path
from typing import Optional

from ring_core.models import utc_now_iso


def archive_old_messages(
    messages: list[dict],
    keep_recent: int = 200,
    archive_path: Optional[Path] = None,
) -> tuple[list[dict], int]:
    safe_keep = max(0, int(keep_recent))
    if len(messages) <= safe_keep:
        return list(messages), 0
    overflow = messages[: len(messages) - safe_keep]
    retained = list(messages[len(messages) - safe_keep :])
    if archive_path is not None:
        archive_path.parent.mkdir(parents=True, exist_ok=True)
        record = {
            "archived_at": utc_now_iso(),
            "archived_count": len(overflow),
            "messages": overflow,
        }
        with archive_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")
    return retained, len(overflow)
