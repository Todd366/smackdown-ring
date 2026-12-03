def pick_dict_keys(source: dict, keys: list[str]) -> dict:
    return {k: source[k] for k in keys if k in source}
