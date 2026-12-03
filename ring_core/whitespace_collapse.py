def collapse_whitespace(text: str | None) -> str:
    if not text:
        return ""
    return " ".join(str(text).split())
