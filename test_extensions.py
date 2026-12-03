from pathlib import Path
import tempfile
import unittest

from ops.export_bundle import create_bundle
from ring_core.audit import persistence_health_report, sha256_file, tail_journal
from ring_core.config import RingConfig
from ring_core.memory_query import memory_stats, search_memories
from ring_core.relay_formatter import format_relay_markdown
from ring_core.workspace_ops import list_workspace_files, preview_text_file


class TestSmackdownExtensions(unittest.TestCase):
    def test_config_memory_audit_relay_workspace_and_bundle(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cfg = RingConfig.from_env(base_dir=root)
            self.assertEqual(cfg.port, 8000)

            mems = [
                {
                    "memory_id": "mem-1",
                    "author_id": "SYS-A",
                    "kind": "decision",
                    "summary": "Keep stdlib HTTP server for Termux reliability",
                    "room_id": "main-ring",
                    "tags": ["termux", "core"],
                    "pinned": True,
                },
                {
                    "memory_id": "mem-2",
                    "author_id": "SYS-B",
                    "kind": "fact",
                    "summary": "Superseded note",
                    "room_id": "main-ring",
                    "tags": ["old"],
                    "pinned": False,
                    "superseded_by_id": "mem-3",
                },
            ]
            found = search_memories(mems, query="termux", pinned_only=True)
            self.assertEqual(len(found), 1)
            stats = memory_stats(mems)
            self.assertEqual(stats["total"], 2)
            self.assertEqual(stats["pinned"], 1)

            jpath = root / "ring_journal.jsonl"
            jpath.write_text('{"event_type":"test","recorded_at":"2026-12-03T00:00:00Z"}\n', encoding="utf-8")
            self.assertEqual(len(tail_journal(jpath, limit=5)), 1)
            self.assertIsNotNone(sha256_file(jpath))
            rep = persistence_health_report(root)
            self.assertTrue(rep["journal_exists"])

            md = format_relay_markdown(
                {
                    "target_participant_id": "SYS-B",
                    "room_id": "main-ring",
                    "ring_message_id": "msg-1",
                    "payload_text": "hello",
                    "included_memories": found,
                }
            )
            self.assertIn("SYS-B", md)

            ws = root / "ws"
            ws.mkdir()
            (ws / "note.txt").write_text("hello workspace", encoding="utf-8")
            self.assertEqual(len(list_workspace_files(ws)), 1)
            self.assertEqual(preview_text_file(ws / "note.txt"), "hello workspace")

            bundle = create_bundle(root, out_dir=root / "exports")
            self.assertTrue(bundle.exists())


if __name__ == "__main__":
    unittest.main()
