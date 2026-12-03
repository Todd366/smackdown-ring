from pathlib import Path
import py_compile
import subprocess
import sys


def patch_app_py(path: Path) -> None:
    src = path.read_text(encoding="utf-8")

    get_anchor = '            if path == "/memory/bootstrap":'
    get_patch = '''            if path == "/memory/verify":
                self._send_json(200, STORE.verify_journal(), req_id=req_id)
                return
            if path == "/memory/bootstrap":'''

    post_anchor = '            if path == "/memory":'
    post_patch = '''            if path == "/memory/supersede":
                old_id = data.get("old_memory_id", "")
                author_id = data.get("author_id", "")
                new_summary = data.get("new_summary", "")
                kind = data.get("kind")
                pinned = data.get("pinned")
                updated = STORE.supersede_memory(
                    old_memory_id=old_id,
                    author_id=author_id,
                    new_summary=new_summary,
                    kind=kind,
                    pinned=pinned,
                )
                if not updated:
                    self._send_error_json(404, "not_found", "Memory entry not found", req_id)
                    return
                self._send_json(200, updated, req_id=req_id)
                return
            if path == "/memory/compact":
                author_id = data.get("author_id", "")
                room_id = data.get("room_id", "main-ring")
                thread_id = data.get("thread_id")
                pin_checkpoint = bool(data.get("pin_checkpoint", True))
                res = STORE.compact_memories(
                    author_id=author_id,
                    room_id=room_id,
                    thread_id=thread_id,
                    pin_checkpoint=pin_checkpoint,
                )
                self._send_json(200, res, req_id=req_id)
                return
            if path == "/memory/rebuild":
                if not self._authorized_admin():
                    self._send_error_json(403, "forbidden", "Invalid or missing admin token", req_id)
                    return
                res = STORE.rebuild_from_journal()
                self._send_json(200, res, req_id=req_id)
                return
            if path == "/memory":'''

    if get_anchor in src and "/memory/verify" not in src:
        src = src.replace(get_anchor, get_patch, 1)
    if post_anchor in src and "/memory/supersede" not in src:
        src = src.replace(post_anchor, post_patch, 1)
    path.write_text(src, encoding="utf-8")


def patch_relay_cli(path: Path) -> None:
    src = path.read_text(encoding="utf-8")

    parser_anchor = '    p_boot = sub.add_parser("bootstrap", help="Generate session memory context briefing")'
    parser_patch = '''    sub.add_parser("verify-journal", help="Verify ring_journal.jsonl integrity")

    p_sup = sub.add_parser("supersede", help="Supersede an existing memory entry")
    p_sup.add_argument("--memory-id", required=True)
    p_sup.add_argument("--author", required=True)
    p_sup.add_argument("--summary", required=True)
    p_sup.add_argument("--kind", default=None)
    p_sup.add_argument("--pin", action="store_true")

    p_cmp = sub.add_parser("compact", help="Compact unpinned memories into a checkpoint")
    p_cmp.add_argument("--author", required=True)
    p_cmp.add_argument("--room", default="main-ring")
    p_cmp.add_argument("--thread", default=None)

    p_boot = sub.add_parser("bootstrap", help="Generate session memory context briefing")'''

    dispatch_anchor = '    elif args.cmd == "bootstrap":'
    dispatch_patch = '''    elif args.cmd == "verify-journal":
        out = _req_json(args.url, "GET", "/memory/verify")
    elif args.cmd == "supersede":
        payload = {
            "old_memory_id": args.memory_id,
            "author_id": args.author,
            "new_summary": args.summary,
            "kind": args.kind,
            "pinned": True if args.pin else None,
        }
        out = _req_json(args.url, "POST", "/memory/supersede", payload)
    elif args.cmd == "compact":
        payload = {
            "author_id": args.author,
            "room_id": args.room,
            "thread_id": args.thread,
            "pin_checkpoint": True,
        }
        out = _req_json(args.url, "POST", "/memory/compact", payload)
    elif args.cmd == "bootstrap":'''

    if parser_anchor in src and '"verify-journal"' not in src:
        src = src.replace(parser_anchor, parser_patch, 1)
    if dispatch_anchor in src and 'args.cmd == "verify-journal"' not in src:
        src = src.replace(dispatch_anchor, dispatch_patch, 1)
    path.write_text(src, encoding="utf-8")


def main() -> None:
    root = Path(__file__).resolve().parent
    patch_app_py(root / "app.py")
    patch_relay_cli(root / "relay_cli.py")

    targets = [
        "ring_core/models.py",
        "ring_core/store.py",
        "app.py",
        "relay_cli.py",
        "test_smackdown_ring.py",
        "apply_upgrade.py",
    ]
    for rel in targets:
        py_compile.compile(str(root / rel), doraise=True)
    print("ALL TARGETS COMPILED OK")

    proc = subprocess.run([sys.executable, "-m", "unittest", "discover", "-v"], cwd=root)
    if proc.returncode != 0:
        sys.exit(proc.returncode)


if __name__ == "__main__":
    main()
