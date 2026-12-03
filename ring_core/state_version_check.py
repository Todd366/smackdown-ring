def inspect_state_version(state: dict) -> dict:
    ver = state.get("version")
    has_ver = ver is not None
    return {
        "has_version": has_ver,
        "version": ver,
        "keys_count": len(state) if isinstance(state, dict) else 0,
    }
