import json
from pathlib import Path


def export_memory_pack(memories: list[dict], room_id: str | None = None) -> dict:
    selected = [
        dict(m) for m in memories
        if room_id is None or m.get("room_id") == room_id
    ]
    return {
        "pack_format": "smackdown-ring-memory-pack-v1",
        "room_filter": room_id,
        "count": len(selected),
        "memories": selected,
    }


def merge_imported_memories(existing: list[dict], imported_payload: dict) -> tuple[list[dict], int]:
    incoming = imported_payload.get("memories") or []
    known_ids = {m.get("memory_id") for m in existing if m.get("memory_id")}
    merged = [dict(m) for m in existing]
    added = 0
    for item in incoming:
        if not isinstance(item, dict) or not item.get("summary"):
            continue
        mid = item.get("memory_id")
        if mid and mid in known_ids:
            continue
        entry = dict(item)
        if mid:
            known_ids.add(mid)
        merged.append(entry)
        added += 1
    return merged, added


def write_pack_file(path: Path, pack: dict) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(pack, indent=2, ensure_ascii=False), encoding="utf-8")
    return path
