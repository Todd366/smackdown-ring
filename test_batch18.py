from pathlib import Path
import tempfile
import unittest


from ring_core.artifact_stats_by_ext import artifact_extensions_summary
from ring_core.handoff_markdown import render_handoff_markdown
from ring_core.journal_replay_check import inspect_journal_replay_readiness
from ring_core.memory_kind_filter import filter_by_kinds
from ring_core.path_normalizer import normalize_rel_path


class TestSmackdownBatch18(unittest.TestCase):
    def test_kinds_handoff_md_replay_check_exts_and_path_norm(self) -> None:
        mems = [{"memory_id": "m1", "kind": "rule", "room_id": "main-ring"}]
        self.assertEqual(len(filter_by_kinds(mems, ["rule"])), 1)

        md = render_handoff_markdown({"handoff_markdown": "# Custom"})
        self.assertEqual(md, "# Custom")

        exts = artifact_extensions_summary({"a1": {"filename": "notes.md"}, "a2": {"filename": "dump.json"}})
        self.assertEqual(exts["md"], 1)

        self.assertEqual(normalize_rel_path("./ring_core//store.py"), "ring_core/store.py")

        with tempfile.TemporaryDirectory() as tmp:
            jp = Path(tmp) / "j.jsonl"
            jp.write_text('{"ok":true}\n', encoding="utf-8")
            info = inspect_journal_replay_readiness(jp)
            self.assertTrue(info["ready"])


if __name__ == "__main__":
    unittest.main()
