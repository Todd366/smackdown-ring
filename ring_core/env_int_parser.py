def parse_int_env(raw: str | None, default: int, min_val: int | None = None) -> int:
    if raw is None or not str(raw).strip():
        val = int(default)
    else:
        try:
            val = int(str(raw).strip())
        except ValueError:
            val = int(default)
    if min_val is not None and val < min_val:
        return int(min_val)
    return val
