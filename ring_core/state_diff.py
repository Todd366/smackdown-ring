def summarize_state_delta(old_state: dict, new_state: dict) -> dict:
    keys = ("participants", "projects", "artifacts", "messages", "memories")
    delta: dict[str, int] = {}
    for k in keys:
        old_val = old_state.get(k) or ([] if k in ("messages", "memories") else {})
        new_val = new_state.get(k) or ([] if k in ("messages", "memories") else {})
        delta[k] = len(new_val) - len(old_val)
    return delta
