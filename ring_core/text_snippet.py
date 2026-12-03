def make_snippet(text: str | None, max_len: int = 140) -> str:
    safe_len = max(10, int(max_len))
    clean = " ".join(str(text or "").split())
    if len(clean) <= safe_len:
        return clean
    return clean[: safe_len - 3].rstrip() + "..."
