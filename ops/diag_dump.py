# Allow both `python -m ops.tool` and `python ops/tool.py` execution.
import sys
from pathlib import Path as _BootstrapPath
_PROJECT_ROOT = str(_BootstrapPath(__file__).resolve().parent.parent)
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import json
from pathlib import Path


from ring_core.audit import persistence_health_report
from ring_core.diagnostics_bundle import assemble_diagnostics
from ring_core.journal_stats import summarize_journal_events
from ring_core.memory_query import memory_stats


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    state_file = root / "ring_state.json"
    memories = []
    if state_file.exists():
        data = json.loads(state_file.read_text(encoding="utf-8"))
        memories = data.get("memories") or []
    bundle = assemble_diagnostics(
        health=persistence_health_report(root),
        memory_stats_dict=memory_stats(memories),
        journal_summary_dict=summarize_journal_events(root / "ring_journal.jsonl"),
    )
    print(json.dumps(bundle, indent=2))


if __name__ == "__main__":
    main()
