def is_state_empty(state: dict) -> bool:
    if not isinstance(state, dict) or not state:
        return True
    has_dicts = any(bool(state.get(k)) for k in ("participants", "projects", "artifacts"))
    has_lists = any(bool(state.get(k)) for k in ("messages", "memories"))
    return not (has_dicts or has_lists)
