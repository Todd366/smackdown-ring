def clean_string_list(values: list[object] | None) -> list[str]:
    if not values:
        return []
    out: list[str] = []
    for item in values:
        if item is None:
            continue
        text = str(item).strip()
        if text and text not in out:
            out.append(text)
    return out
