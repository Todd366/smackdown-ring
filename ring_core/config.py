from dataclasses import dataclass
import os
from pathlib import Path
from typing import Optional


@dataclass(frozen=True)
class RingConfig:
    base_dir: Path
    host: str
    port: int
    max_upload_bytes: int
    backup_keep: int
    admin_token: str
    require_active_author: bool
    require_participant_keys: bool

    @classmethod
    def from_env(cls, base_dir: Optional[Path] = None) -> "RingConfig":
        root = (base_dir or Path(__file__).resolve().parent.parent).resolve()
        return cls(
            base_dir=root,
            host=os.environ.get("RING_HOST", "127.0.0.1"),
            port=int(os.environ.get("RING_PORT", "8000")),
            max_upload_bytes=int(os.environ.get("RING_MAX_UPLOAD_BYTES", str(10 * 1024 * 1024))),
            backup_keep=max(1, int(os.environ.get("RING_BACKUP_KEEP", "10"))),
            admin_token=os.environ.get("RING_ADMIN_TOKEN", "").strip(),
            require_active_author=os.environ.get("RING_REQUIRE_ACTIVE_AUTHOR", "0").strip().lower()
            in ("1", "true", "yes"),
            require_participant_keys=os.environ.get("RING_REQUIRE_PARTICIPANT_KEYS", "0").strip().lower() in ("1", "true", "yes"),
        )
