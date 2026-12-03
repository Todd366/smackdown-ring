def strip_suffix_casefold(text: str, suffix: str) -> str:
    if not text or not suffix:
        return text or ""
    if text.lower().endswith(suffix.lower()):
        return text[: len(text) - len(suffix)]
    return text
