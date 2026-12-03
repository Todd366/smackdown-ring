REQUIRED_STATE_KEYS = ("participants", "projects", "artifacts", "messages", "memories")


def validate_state_envelope(data: object) -> tuple[bool, list[str]]:
    if not isinstance(data, dict):
        return False, ["state root must be a JSON object"]
    missing = [k for k in REQUIRED_STATE_KEYS if k not in data]
    errors = [f"missing key: {k}" for k in missing]
    if "messages" in data and not isinstance(data["messages"], list):
        errors.append("messages must be a list")
    if "memories" in data and not isinstance(data["memories"], list):
        errors.append("memories must be a list")
    for dict_key in ("participants", "projects", "artifacts"):
        if dict_key in data and not isinstance(data[dict_key], dict):
            errors.append(f"{dict_key} must be a dict")
    return (len(errors) == 0), errors
