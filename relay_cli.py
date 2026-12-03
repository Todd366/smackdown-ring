import argparse
import json
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def _req_json(base_url: str, method: str, path: str, payload: dict | None = None) -> object:
    url = f"{base_url.rstrip('/')}{path}"
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {"Content-Type": "application/json"} if payload is not None else {}
    req = Request(url, data=data, headers=headers, method=method)
    try:
        with urlopen(req, timeout=10) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise SystemExit(f"HTTP {exc.code} on {path}: {body}") from exc
    except URLError as exc:
        raise SystemExit(f"Could not reach {url}: {exc.reason}") from exc


def main() -> None:
    parser = argparse.ArgumentParser(description="Smackdown Ring CLI Relay & Memory Helper")
    parser.add_argument("--url", default="http://127.0.0.1:8000", help="Ring server URL")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("status", help="Show server health and counts")
    sub.add_parser("participants", help="List registered participants")
    sub.add_parser("projects", help="List projects")
    sub.add_parser("artifacts", help="List uploaded artifacts")

    p_msg = sub.add_parser("messages", help="List room messages")
    p_msg.add_argument("--room", default="main-ring")
    p_msg.add_argument("--thread", default=None)
    p_msg.add_argument("--limit", type=int, default=20)

    p_post = sub.add_parser("post", help="Post a message to the ring")
    p_post.add_argument("--author", required=True)
    p_post.add_argument("--content", required=True)
    p_post.add_argument("--room", default="main-ring")
    p_post.add_argument("--thread", default=None)
    p_post.add_argument("--challenge", default=None)
    p_post.add_argument("--artifacts", default="", help="Comma-separated artifact IDs")

    p_rem = sub.add_parser("remember", help="Commit a durable memory entry")
    p_rem.add_argument("--author", required=True)
    p_rem.add_argument("--summary", required=True)
    p_rem.add_argument(
        "--kind",
        default="fact",
        choices=["fact", "decision", "rule", "checkpoint", "challenge_outcome"],
    )
    p_rem.add_argument("--room", default="main-ring")
    p_rem.add_argument("--thread", default=None)
    p_rem.add_argument("--project", default=None)
    p_rem.add_argument("--tags", default="", help="Comma-separated tags")
    p_rem.add_argument("--pin", action="store_true", help="Pin memory for relays and bootstrap")

    p_mems = sub.add_parser("memories", help="List stored memory entries")
    p_mems.add_argument("--room", default=None)
    p_mems.add_argument("--kind", default=None)
    p_mems.add_argument("--pinned-only", action="store_true")
    p_mems.add_argument("--limit", type=int, default=50)

    sub.add_parser("verify-journal", help="Verify ring_journal.jsonl integrity")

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

    p_boot = sub.add_parser("bootstrap", help="Generate session memory context briefing")
    p_boot.add_argument("--room", default="main-ring")
    p_boot.add_argument("--thread", default=None)
    p_boot.add_argument("--target", default=None)
    p_boot.add_argument("--out", default=None, help="Optional file path to write briefing")

    p_relay = sub.add_parser("relay", help="Generate relay packet(s) for a message")
    p_relay.add_argument("--message-id", required=True)
    p_relay.add_argument("--targets", required=True, help="Comma-separated target system IDs")
    p_relay.add_argument("--out", default=None, help="Optional file path to write packet(s)")

    args = parser.parse_args()

    if args.cmd == "status":
        out = _req_json(args.url, "GET", "/health")
    elif args.cmd == "participants":
        out = _req_json(args.url, "GET", "/participants")
    elif args.cmd == "projects":
        out = _req_json(args.url, "GET", "/projects")
    elif args.cmd == "artifacts":
        out = _req_json(args.url, "GET", "/artifacts")
    elif args.cmd == "messages":
        q = f"/ring/messages?room_id={args.room}&limit={args.limit}"
        if args.thread:
            q += f"&thread_id={args.thread}"
        out = _req_json(args.url, "GET", q)
    elif args.cmd == "post":
        art_ids = [x.strip() for x in args.artifacts.split(",") if x.strip()]
        payload = {
            "author_id": args.author,
            "content": args.content,
            "room_id": args.room,
            "thread_id": args.thread,
            "challenge_target_id": args.challenge,
            "artifact_ids": art_ids,
        }
        out = _req_json(args.url, "POST", "/ring/messages", payload)
    elif args.cmd == "remember":
        tags = [t.strip() for t in args.tags.split(",") if t.strip()]
        payload = {
            "author_id": args.author,
            "summary": args.summary,
            "kind": args.kind,
            "room_id": args.room,
            "thread_id": args.thread,
            "project_id": args.project,
            "tags": tags,
            "pinned": bool(args.pin),
        }
        out = _req_json(args.url, "POST", "/memory", payload)
    elif args.cmd == "memories":
        params = [f"limit={args.limit}"]
        if args.room:
            params.append(f"room_id={args.room}")
        if args.kind:
            params.append(f"kind={args.kind}")
        if args.pinned_only:
            params.append("pinned_only=1")
        out = _req_json(args.url, "GET", "/memory?" + "&".join(params))
    elif args.cmd == "verify-journal":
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
    elif args.cmd == "bootstrap":
        params = [f"room_id={args.room}"]
        if args.thread:
            params.append(f"thread_id={args.thread}")
        if args.target:
            params.append(f"target_id={args.target}")
        out = _req_json(args.url, "GET", "/memory/bootstrap?" + "&".join(params))
        if args.out:
            Path(args.out).write_text(json.dumps(out, indent=2), encoding="utf-8")
    elif args.cmd == "relay":
        targets = [t.strip() for t in args.targets.split(",") if t.strip()]
        packets = [
            _req_json(args.url, "GET", f"/relay/{args.message_id}/target/{t}")
            for t in targets
        ]
        out = packets[0] if len(packets) == 1 else packets
        if args.out:
            Path(args.out).write_text(json.dumps(out, indent=2), encoding="utf-8")
    else:
        out = {}

    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()


# === SMACKDOWN_RING_CORE_WIRING_START ===
def _safe_import_relay_helpers():
    loaded = {}
    specs = [
        ("ring_core.relay_payload_check", "validate_relay_payload"),
        ("ring_core.relay_batch_builder", "build_relay_batch"),
        ("ring_core.relay_target_names", "resolve_target_names"),
        ("ring_core.relay_target_validator", "filter_valid_targets"),
        ("ring_core.memory_recent_pinned", "recent_pinned_memories"),
        ("ring_core.memory_recent_by_kind_and_room", "recent_memories_filtered"),
        ("ring_core.text_snippet", "make_snippet"),
    ]
    for mod_name, attr_name in specs:
        try:
            mod = __import__(mod_name, fromlist=[attr_name])
            loaded[attr_name] = getattr(mod, attr_name, None)
        except Exception:
            loaded[attr_name] = None
    return loaded


RELAY_HELPERS = _safe_import_relay_helpers()


def prepare_relay_dispatch(
    room_id: str,
    source_id: str,
    targets: list[str],
    content: str,
    participants: dict[str, dict] | None = None,
    known_ids: set[str] | None = None,
) -> dict:
    val_fn = RELAY_HELPERS.get("validate_relay_payload")
    batch_fn = RELAY_HELPERS.get("build_relay_batch")
    names_fn = RELAY_HELPERS.get("resolve_target_names")
    filter_fn = RELAY_HELPERS.get("filter_valid_targets")
    snip_fn = RELAY_HELPERS.get("make_snippet")

    payload = {"room_id": room_id, "source_id": source_id, "content": content}
    ok, reason = val_fn(payload) if callable(val_fn) else (bool(str(content).strip()), "ok")
    if not ok:
        return {"ok": False, "error": reason, "batch": None, "invalid_targets": list(targets or [])}

    clean_targets = list(targets or [])
    invalid_targets: list[str] = []
    if callable(filter_fn):
        clean_targets, invalid_targets = filter_fn(clean_targets, known_ids=known_ids)

    batch = batch_fn(room_id, source_id, clean_targets, content) if callable(batch_fn) else {
        "room_id": room_id,
        "source_id": source_id,
        "targets": clean_targets,
        "target_count": len(clean_targets),
        "content": content,
    }
    resolved_names = names_fn(clean_targets, participants or {}) if callable(names_fn) else clean_targets
    preview = snip_fn(content, max_len=120) if callable(snip_fn) else str(content)[:120]

    return {
        "ok": True,
        "error": None,
        "batch": batch,
        "resolved_targets": resolved_names,
        "invalid_targets": invalid_targets,
        "preview": preview,
    }
# === SMACKDOWN_RING_CORE_WIRING_END ===
