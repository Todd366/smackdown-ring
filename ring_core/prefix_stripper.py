def strip_prefix_casefold(text: str, prefix: str) -> str:
    if not text or not prefix:
        return text or ""
    if text.lower().startswith(prefix.lower()):
        return text[len(prefix):]
    return text
