def measure_payload_bytes(payload: dict) -> int:
    import json

    if not isinstance(payload, dict):
        return 0
    return len(json.dumps(payload, ensure_ascii=False).encode("utf-8"))
