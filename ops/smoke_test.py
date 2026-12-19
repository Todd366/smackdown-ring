# Allow both `python -m ops.tool` and `python ops/tool.py` execution.
import sys
from pathlib import Path as _BootstrapPath
_PROJECT_ROOT = str(_BootstrapPath(__file__).resolve().parent.parent)
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import json
import tempfile
from pathlib import Path


from ring_core.models import MemoryEntryCreate, MemoryKind
from ring_core.store import RingStore


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        store = RingStore(base_dir=Path(tmp))
        m = store.commit_memory(
            MemoryEntryCreate(
                author_id="SMOKE-BOT",
                summary="Smoke test memory write and reload",
                kind=MemoryKind.CHECKPOINT,
                pinned=True,
            )
        )
        reloaded = RingStore(base_dir=Path(tmp))
        print(json.dumps({"smoke_ok": len(reloaded.memories) == 1, "memory_id": m["memory_id"]}))


if __name__ == "__main__":
    main()
