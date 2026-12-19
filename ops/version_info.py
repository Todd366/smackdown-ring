# Allow both `python -m ops.tool` and `python ops/tool.py` execution.
import sys
from pathlib import Path as _BootstrapPath
_PROJECT_ROOT = str(_BootstrapPath(__file__).resolve().parent.parent)
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import json


from ring_core.release_info import release_metadata


def main() -> None:
    print(json.dumps(release_metadata(), indent=2))


if __name__ == "__main__":
    main()
