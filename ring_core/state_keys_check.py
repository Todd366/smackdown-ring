def inspect_state_structure(state: dict) -> dict:
    expected = ["participants", "projects", "artifacts", "messages", "memories"]
    present = {k: (k in state) for k in expected}
    extra_keys = sorted(k for k in state.keys() if k not in expected)
    return {
        "present": present,
        "all_expected_present": all(present.values()),
        "extra_keys": extra_keys,
    }
