import json
from typing import Any


def safe_parse_json_object(raw: str) -> tuple[bool, dict[str, Any] | None]:
    if not isinstance(raw, str) or not raw.strip():
        return False, None
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError:
        return False, None
    if not isinstance(parsed, dict):
        return False, None
    return True, parsed
