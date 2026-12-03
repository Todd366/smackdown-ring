def count_non_empty_lines(text: str | None) -> int:
    if not text:
        return 0
    return sum(1 for ln in str(text).splitlines() if ln.strip())
