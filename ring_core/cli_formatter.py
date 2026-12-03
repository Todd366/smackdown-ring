import json


def format_cli_output(payload: object, as_json: bool = True) -> str:
    if as_json:
        return json.dumps(payload, indent=2, ensure_ascii=False)
    if isinstance(payload, list):
        return "\n".join(str(x) for x in payload)
    if isinstance(payload, dict):
        return "\n".join(f"{k}: {v}" for k, v in payload.items())
    return str(payload)
