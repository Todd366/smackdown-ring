def merge_flat_dicts(base: dict, override: dict) -> dict:
    merged = dict(base)
    for k, v in override.items():
        if v is not None:
            merged[k] = v
    return merged
