import re


_SECRET_PATTERNS = [
    re.compile(r"sk-[A-Za-z0-9_-]{12,}"),
    re.compile(r"AIza[0-9A-Za-z_-]{20,}"),
    re.compile(r"(?i)(bearer\s+)[A-Za-z0-9._-]{12,}"),
]


def redact_sensitive_tokens(text: str) -> str:
    cleaned = text
    for pat in _SECRET_PATTERNS:
        cleaned = pat.sub("[REDACTED_TOKEN]", cleaned)
    return cleaned
