import json
from pathlib import Path
import tempfile


def write_json_atomic(target: Path, payload: object) -> Path:
    target.parent.mkdir(parents=True, exist_ok=True)
    data = json.dumps(payload, indent=2, ensure_ascii=False)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=target.parent, delete=False) as tf:
        tf.write(data)
        tmp_name = tf.name
    Path(tmp_name).replace(target)
    return target
