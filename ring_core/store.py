import hashlib
import json
import hmac
import secrets
from pathlib import Path
import threading
from typing import Optional
from uuid import uuid4

from ring_core.models import (
    ConnectionMode,
    MemoryEntryCreate,
    MemoryKind,
    ParticipantApprovalRequest,
    ParticipantRegisterRequest,
    ParticipantStatus,
    ProjectCreate,
    RelayPacket,
    RingMessageCreate,
    ValidationError,
    validate_identifier,
    utc_now_iso,
)
from ring_core.supabase_persistence import SupabasePersistence

SCHEMA_VERSION = 2


def _to_connection_mode(val: Optional[ConnectionMode | str]) -> ConnectionMode:
    if isinstance(val, ConnectionMode):
        return val
    if isinstance(val, str):
        return ConnectionMode(val)
    return ConnectionMode.MANUAL_RELAY


def _is_within(child: Path, parent: Path) -> bool:
    try:
        child.resolve().relative_to(parent.resolve())
        return True
    except ValueError:
        return False


class RingStore:
    def __init__(
        self,
        base_dir: Path | None = None,
        max_upload_bytes: int = 10 * 1024 * 1024,
        backup_keep: int = 10,
        persistence: SupabasePersistence | None = None,
    ) -> None:
        self._lock = threading.RLock()
        self.base_dir = (base_dir or Path.cwd()).resolve()
        self.persistence = persistence
        self.max_upload_bytes = max_upload_bytes
        self.backup_keep = max(1, int(backup_keep))
        self.uploads_dir = (self.base_dir / "uploads").resolve()
        self.projects_dir = (self.base_dir / "projects").resolve()
        self.backups_dir = (self.base_dir / "backups").resolve()
        self.state_file = (self.base_dir / "ring_state.json").resolve()
        self.checksum_file = (self.base_dir / "ring_state.sha256").resolve()
        self.journal_file = (self.base_dir / "ring_journal.jsonl").resolve()

        self.uploads_dir.mkdir(parents=True, exist_ok=True)
        self.projects_dir.mkdir(parents=True, exist_ok=True)
        self.backups_dir.mkdir(parents=True, exist_ok=True)

        self.participants: dict[str, dict] = {}
        self.projects: dict[str, dict] = {}
        self.artifacts: dict[str, dict] = {}
        self.messages: list[dict] = []
        self.memories: list[dict] = []
        self.last_event_id: str | None = None
        if self.persistence:
            self._sync_remote_files()
        self._load_state()
        journal_event_id = self._last_journal_event_id()
        if (
            self.persistence
            and journal_event_id
            and self.last_event_id != journal_event_id
        ):
            self.rebuild_from_journal()
            self._load_state()
        if self.persistence:
            self._migrate_local_artifacts()

    def _migrate_local_artifacts(self) -> None:
        changed = False
        for artifact in self.artifacts.values():
            if artifact.get("storage_key"):
                continue
            file_path = Path(artifact["stored_path"]).resolve()
            if not any(_is_within(file_path, root) for root in (self.uploads_dir, self.projects_dir)):
                raise RuntimeError("Cannot migrate artifact outside the configured data directory.")
            if not file_path.is_file():
                raise RuntimeError(
                    f"Cannot migrate missing local artifact {artifact.get('artifact_id', 'unknown')}."
                )
            storage_key = f"artifacts/{artifact['artifact_id']}/{file_path.name}"
            self.persistence.upload_artifact(
                storage_key,
                file_path.read_bytes(),
                artifact.get("content_type") or "application/octet-stream",
            )
            artifact["storage_key"] = storage_key
            changed = True
        if changed:
            self._save_state()

    def _sync_remote_files(self) -> None:
        remote_journal = self.persistence.load_journal()
        local_records = []
        if self.journal_file.is_file():
            records = []
            for line_number, line in enumerate(
                self.journal_file.read_text(encoding="utf-8").splitlines(), start=1
            ):
                if not line.strip():
                    continue
                try:
                    record = json.loads(line)
                except json.JSONDecodeError as exc:
                    raise RuntimeError(
                        f"Cannot migrate malformed journal entry on line {line_number}."
                    ) from exc
                if not isinstance(record, dict) or not record.get("event_id"):
                    raise RuntimeError(f"Cannot migrate invalid journal entry on line {line_number}.")
                records.append(record)
            local_records = records
        remote_event_ids = {record.get("event_id") for record in remote_journal}
        for record in local_records:
            if record["event_id"] not in remote_event_ids:
                self.persistence.append_journal(record)
                remote_event_ids.add(record["event_id"])
        if local_records and (not remote_journal or len(remote_event_ids) > len(remote_journal)):
            remote_journal = self.persistence.load_journal()
        if remote_journal:
            lines = [json.dumps(record, ensure_ascii=False) for record in remote_journal]
            self.journal_file.write_text("\n".join(lines) + "\n", encoding="utf-8")

        remote_snapshot = self.persistence.load_snapshot()
        if remote_snapshot:
            snapshot_text = remote_snapshot["snapshot_text"]
            checksum = remote_snapshot["checksum"]
            self.state_file.write_text(snapshot_text, encoding="utf-8")
            self.checksum_file.write_text(f"{checksum}  ring_state.json\n", encoding="utf-8")
        elif self.state_file.is_file():
            raw_bytes = self.state_file.read_bytes()
            try:
                local_data = json.loads(raw_bytes.decode("utf-8"))
                expected = (
                    self.checksum_file.read_text(encoding="utf-8").strip().split()[0]
                    if self.checksum_file.is_file()
                    else ""
                )
            except (OSError, json.JSONDecodeError, IndexError) as exc:
                raise RuntimeError("Cannot migrate unreadable local state to Supabase.") from exc
            checksum = self._compute_digest(raw_bytes)
            if not isinstance(local_data, dict) or (expected and expected != checksum):
                raise RuntimeError("Cannot migrate invalid or checksum-mismatched local state to Supabase.")
            self.persistence.save_snapshot(raw_bytes.decode("utf-8"), checksum)

    def _compute_digest(self, raw_bytes: bytes) -> str:
        return hashlib.sha256(raw_bytes).hexdigest()

    def _last_journal_event_id(self) -> str | None:
        if not self.journal_file.is_file():
            return None
        last_event_id = None
        for line in self.journal_file.read_text(encoding="utf-8").splitlines():
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                continue
            if (
                isinstance(record, dict)
                and isinstance(record.get("event_id"), str)
                and isinstance(record.get("payload"), dict)
            ):
                last_event_id = record["event_id"]
        return last_event_id

    def _append_journal(self, event_type: str, payload: dict) -> None:
        record = {
            "event_id": f"evt-{uuid4().hex[:10]}",
            "event_type": event_type,
            "recorded_at": utc_now_iso(),
            "payload": payload,
        }
        line = json.dumps(record, ensure_ascii=False) + "\n"
        with self.journal_file.open("a", encoding="utf-8") as fh:
            fh.write(line)
        if self.persistence:
            self.persistence.append_journal(record)
        self.last_event_id = record["event_id"]

    def _rotate_backups(self, raw_bytes: bytes) -> None:
        stamp = utc_now_iso().replace(":", "-").replace(".", "-")
        snap_path = self.backups_dir / f"ring_state_{stamp}_{uuid4().hex[:6]}.json"
        snap_path.write_bytes(raw_bytes)
        snaps = sorted(self.backups_dir.glob("ring_state_*.json"))
        if len(snaps) > self.backup_keep:
            for old in snaps[: len(snaps) - self.backup_keep]:
                try:
                    old.unlink()
                except OSError:
                    pass

    def _load_state(self) -> None:
        with self._lock:
            if not self.state_file.exists():
                return
            try:
                raw_bytes = self.state_file.read_bytes()
                if self.checksum_file.exists():
                    expected = self.checksum_file.read_text(encoding="utf-8").strip().split()[0]
                    actual = self._compute_digest(raw_bytes)
                    if expected and expected != actual:
                        raise ValueError("State checksum mismatch.")
                data = json.loads(raw_bytes.decode("utf-8"))
            except (OSError, json.JSONDecodeError, ValueError):
                corrupt_backup = self.base_dir / f"ring_state.corrupt.{uuid4().hex[:6]}.json"
                try:
                    self.state_file.replace(corrupt_backup)
                except OSError:
                    pass
                snaps = sorted(self.backups_dir.glob("ring_state_*.json"), reverse=True)
                for snap in snaps:
                    try:
                        recovered = json.loads(snap.read_text(encoding="utf-8"))
                        if isinstance(recovered, dict):
                            data = recovered
                            break
                    except (OSError, json.JSONDecodeError):
                        continue
                else:
                    return
            if not isinstance(data, dict):
                return
            self.participants = data.get("participants", {}) or {}
            self.projects = data.get("projects", {}) or {}
            self.artifacts = data.get("artifacts", {}) or {}
            self.messages = data.get("messages", []) or []
            self.memories = data.get("memories", []) or []
            self.last_event_id = data.get("last_event_id")
            for project in self.projects.values():
                old_path = Path(project.get("workspace_path", "workspace"))
                workspace = (self.projects_dir / old_path.name).resolve()
                if not _is_within(workspace, self.projects_dir):
                    raise ValueError("Project workspace path violates storage boundary.")
                workspace.mkdir(parents=True, exist_ok=True)
                project["workspace_path"] = str(workspace)
            for artifact in self.artifacts.values():
                stored_name = Path(artifact.get("stored_path", "artifact.bin")).name
                project_id = artifact.get("project_id")
                target_dir = (
                    Path(self.projects[project_id]["workspace_path"])
                    if project_id in self.projects
                    else self.uploads_dir
                )
                artifact["stored_path"] = str((target_dir / stored_name).resolve())

    def _save_state(self) -> None:
        with self._lock:
            snapshot = {
                "schema_version": SCHEMA_VERSION,
                "updated_at": utc_now_iso(),
                "last_event_id": self.last_event_id,
                "participants": self.participants,
                "projects": self.projects,
                "artifacts": self.artifacts,
                "messages": self.messages,
                "memories": self.memories,
            }
            raw_bytes = json.dumps(snapshot, indent=2, ensure_ascii=False).encode("utf-8")
            digest = self._compute_digest(raw_bytes)

            tmp_file = self.base_dir / f".ring_state.{uuid4().hex[:8]}.tmp"
            tmp_file.write_bytes(raw_bytes)
            tmp_file.replace(self.state_file)
            self.checksum_file.write_text(f"{digest}  ring_state.json\n", encoding="utf-8")
            self._rotate_backups(raw_bytes)
            if self.persistence:
                self.persistence.save_snapshot(raw_bytes.decode("utf-8"), digest)

    @staticmethod
    def _public_participant(record: dict) -> dict:
        public = dict(record)
        public.pop("api_key_hash", None)
        public.pop("api_key_issued_at", None)
        return public

    def authenticate_participant(self, api_key: str) -> Optional[dict]:
        if not isinstance(api_key, str) or not api_key.startswith("srk_") or len(api_key) > 256:
            return None
        supplied_hash = hashlib.sha256(api_key.encode("utf-8")).hexdigest()
        with self._lock:
            for record in self.participants.values():
                stored_hash = record.get("api_key_hash") or ""
                if stored_hash and hmac.compare_digest(supplied_hash, stored_hash):
                    if record.get("status") != ParticipantStatus.ACTIVE.value:
                        return None
                    return self._public_participant(record)
        return None

    def register_participant(self, req: ParticipantRegisterRequest) -> dict:
        with self._lock:
            existing = self.participants.get(req.participant_id)
            if existing:
                raise ValidationError("Participant ID is already registered; contact an administrator for changes.")
            now = utc_now_iso()
            conn_mode = _to_connection_mode(req.connection_mode)
            record = {
                "participant_id": req.participant_id,
                "platform_name": req.platform_name.strip(),
                "model_info": req.model_info,
                "session_ref": req.session_ref,
                "connection_mode": conn_mode.value,
                "execution_env": req.execution_env.strip(),
                "capabilities": list(req.capabilities),
                "accepts_challenges": req.accepts_challenges,
                "shares_workspace_by_default": req.shares_workspace_by_default,
                "notes": req.notes,
                "status": ParticipantStatus.PENDING_APPROVAL.value,
                "registered_at": now,
                "updated_at": now,
                "api_key_hash": None,
                "api_key_issued_at": None,
            }
            self.participants[req.participant_id] = record
            self._append_journal("participant_registered", record)
            self._save_state()
            return self._public_participant(record)

    def approve_participant(
        self, participant_id: str, req: ParticipantApprovalRequest
    ) -> Optional[dict]:
        pid = validate_identifier(participant_id, "participant_id")
        with self._lock:
            record = self.participants.get(pid)
            if not record:
                return None
            record["status"] = (
                ParticipantStatus.ACTIVE.value
                if req.approve
                else ParticipantStatus.SUSPENDED.value
            )
            issued_key = None
            if req.approve:
                issued_key = "srk_" + secrets.token_urlsafe(32)
                record["api_key_hash"] = hashlib.sha256(issued_key.encode("utf-8")).hexdigest()
                record["api_key_issued_at"] = utc_now_iso()
                record.pop("api_key_revoked_at", None)
            else:
                record["api_key_hash"] = None
                record["api_key_revoked_at"] = utc_now_iso()
            if req.session_ref is not None:
                record["session_ref"] = req.session_ref
            if req.connection_mode is not None:
                record["connection_mode"] = _to_connection_mode(req.connection_mode).value
            record["updated_at"] = utc_now_iso()
            self._append_journal("participant_approval_updated", record)
            self._save_state()
            result = self._public_participant(record)
            if issued_key:
                result["api_key"] = issued_key
            return result

    def list_participants(self, status: Optional[ParticipantStatus] = None) -> list[dict]:
        with self._lock:
            items = [self._public_participant(p) for p in self.participants.values()]
            if status:
                target = status.value if isinstance(status, ParticipantStatus) else str(status)
                items = [p for p in items if p["status"] == target]
            return items

    def create_project(self, req: ProjectCreate) -> dict:
        with self._lock:
            project_id = f"proj-{uuid4().hex[:8]}"
            slug = "".join(
                ch if ch.isalnum() or ch in ("_", "-") else "_"
                for ch in req.title.strip().lower()
            ).strip("_")[:32] or "workspace"
            folder_name = f"{project_id}_{slug}"
            project_path = (self.projects_dir / folder_name).resolve()
            if not _is_within(project_path, self.projects_dir):
                raise ValidationError("Invalid project workspace path.")
            project_path.mkdir(parents=True, exist_ok=True)

            record = {
                "project_id": project_id,
                "title": req.title.strip(),
                "owner_id": req.owner_id,
                "description": req.description,
                "built_in_external_sandbox": req.built_in_external_sandbox,
                "room_id": req.room_id,
                "workspace_path": str(project_path),
                "artifact_ids": [],
                "created_at": utc_now_iso(),
            }
            self.projects[project_id] = record
            self._append_journal("project_created", record)
            self._save_state()
            return dict(record)

    def save_artifact(
        self,
        filename: str,
        content: bytes,
        content_type: Optional[str],
        uploaded_by: str,
        project_id: Optional[str] = None,
        room_id: str = "main-ring",
    ) -> dict:
        if len(content) > self.max_upload_bytes:
            raise ValidationError(
                f"Artifact size ({len(content)} bytes) exceeds limit ({self.max_upload_bytes} bytes)."
            )
        uploader = validate_identifier(uploaded_by, "uploaded_by")
        room = validate_identifier(room_id, "room_id")

        with self._lock:
            artifact_id = f"art-{uuid4().hex[:8]}"
            raw_name = Path(filename).name or "artifact.bin"
            safe_name = "".join(
                ch if ch.isalnum() or ch in (".", "_", "-") else "_"
                for ch in raw_name
            ).lstrip(".") or "artifact.bin"
            stored_name = f"{artifact_id}_{safe_name}"

            resolved_project_id: Optional[str] = None
            if project_id:
                pid = validate_identifier(project_id, "project_id")
                if pid not in self.projects:
                    raise ValidationError(f"Unknown project_id: {pid}")
                target_dir = Path(self.projects[pid]["workspace_path"]).resolve()
                if not _is_within(target_dir, self.projects_dir):
                    raise ValidationError("Project workspace outside allowed root.")
                resolved_project_id = pid
            else:
                target_dir = self.uploads_dir

            file_path = (target_dir / stored_name).resolve()
            if not _is_within(file_path, self.base_dir):
                raise ValidationError("Artifact target path outside base directory.")
            file_path.write_bytes(content)

            storage_key = f"artifacts/{artifact_id}/{stored_name}"
            if self.persistence:
                self.persistence.upload_artifact(
                    storage_key,
                    content,
                    (content_type or "application/octet-stream").split(";")[0].strip(),
                )

            if resolved_project_id:
                self.projects[resolved_project_id]["artifact_ids"].append(artifact_id)

            record = {
                "artifact_id": artifact_id,
                "filename": safe_name,
                "stored_path": str(file_path),
                "size_bytes": len(content),
                "sha256": self._compute_digest(content),
                "content_type": (content_type or "application/octet-stream").split(";")[0].strip(),
                "uploaded_by": uploader,
                "project_id": resolved_project_id,
                "room_id": room,
                "created_at": utc_now_iso(),
            }
            if self.persistence:
                record["storage_key"] = storage_key
            self.artifacts[artifact_id] = record
            self._append_journal("artifact_saved", record)
            self._save_state()
            return dict(record)

    def resolve_artifact_file(self, artifact_id: str) -> Optional[tuple[dict, Path]]:
        aid = validate_identifier(artifact_id, "artifact_id")
        with self._lock:
            art = self.artifacts.get(aid)
            if not art:
                return None
            file_path = Path(art["stored_path"]).resolve()
            allowed_roots = (self.uploads_dir, self.projects_dir)
            if not any(_is_within(file_path, root) for root in allowed_roots):
                raise ValidationError("Artifact path violates storage boundary.")
            if not file_path.is_file():
                storage_key = art.get("storage_key")
                if not self.persistence or not storage_key:
                    return None
                file_path.parent.mkdir(parents=True, exist_ok=True)
                file_path.write_bytes(self.persistence.download_artifact(storage_key))
            return dict(art), file_path

    def materialize_project_artifacts(self, project_id: str) -> None:
        with self._lock:
            if project_id not in self.projects:
                raise ValidationError(f"Unknown project_id: {project_id}")
            artifact_ids = [
                artifact_id
                for artifact_id, artifact in self.artifacts.items()
                if artifact.get("project_id") == project_id
            ]
            for artifact_id in artifact_ids:
                self.resolve_artifact_file(artifact_id)

    def post_message(self, req: RingMessageCreate, require_active_participant: bool = False) -> dict:
        with self._lock:
            author = self.participants.get(req.author_id)
            if require_active_participant:
                if not author:
                    raise ValidationError(f"Author '{req.author_id}' is not registered.")
                if author.get("status") != ParticipantStatus.ACTIVE.value:
                    raise ValidationError(
                        f"Author '{req.author_id}' status is '{author.get('status')}'; active approval required."
                    )

            for aid in req.artifact_ids:
                if aid not in self.artifacts:
                    raise ValidationError(f"Referenced artifact '{aid}' does not exist.")

            if req.connection_mode_used is not None:
                mode = _to_connection_mode(req.connection_mode_used).value
            elif author:
                mode = author["connection_mode"]
            else:
                mode = ConnectionMode.MANUAL_RELAY.value

            msg = {
                "message_id": f"msg-{uuid4().hex[:8]}",
                "author_id": req.author_id,
                "author_platform": author["platform_name"] if author else "external-system",
                "author_model": author.get("model_info") if author else None,
                "content": req.content,
                "room_id": req.room_id,
                "thread_id": req.thread_id,
                "source_session_ref": (
                    req.source_session_ref
                    or (author.get("session_ref") if author else None)
                ),
                "connection_mode_used": mode,
                "challenge_target_id": req.challenge_target_id,
                "artifact_ids": list(req.artifact_ids),
                "created_at": utc_now_iso(),
            }
            self.messages.append(msg)
            self._append_journal("message_posted", msg)
            self._save_state()
            return dict(msg)

    def list_messages(
        self,
        room_id: str = "main-ring",
        limit: int = 50,
        thread_id: Optional[str] = None,
    ) -> list[dict]:
        safe_limit = max(1, min(int(limit), 500))
        with self._lock:
            filtered = [dict(m) for m in self.messages if m["room_id"] == room_id]
            if thread_id:
                filtered = [m for m in filtered if m.get("thread_id") == thread_id]
            return filtered[-safe_limit:]

    def commit_memory(self, req: MemoryEntryCreate) -> dict:
        with self._lock:
            if req.project_id and req.project_id not in self.projects:
                raise ValidationError(f"Unknown project_id: {req.project_id}")
            if req.source_message_id and not any(
                m.get("message_id") == req.source_message_id for m in self.messages
            ):
                raise ValidationError(f"Unknown source_message_id: {req.source_message_id}")

            entry = {
                "memory_id": f"mem-{uuid4().hex[:8]}",
                "author_id": req.author_id,
                "kind": req.kind.value if isinstance(req.kind, MemoryKind) else str(req.kind),
                "summary": req.summary.strip(),
                "room_id": req.room_id,
                "thread_id": req.thread_id,
                "project_id": req.project_id,
                "tags": list(req.tags),
                "pinned": req.pinned,
                "source_message_id": req.source_message_id,
                "created_at": utc_now_iso(),
            }
            self.memories.append(entry)
            self._append_journal("memory_committed", entry)
            self._save_state()
            return dict(entry)

    def list_memories(
        self,
        room_id: Optional[str] = None,
        thread_id: Optional[str] = None,
        project_id: Optional[str] = None,
        kind: Optional[str] = None,
        pinned_only: bool = False,
        limit: int = 100,
    ) -> list[dict]:
        safe_limit = max(1, min(int(limit), 500))
        with self._lock:
            items = [dict(m) for m in self.memories]
            if room_id:
                items = [m for m in items if m.get("room_id") == room_id]
            if thread_id:
                items = [m for m in items if m.get("thread_id") == thread_id]
            if project_id:
                items = [m for m in items if m.get("project_id") == project_id]
            if kind:
                items = [m for m in items if m.get("kind") == kind]
            if pinned_only:
                items = [m for m in items if m.get("pinned") is True]
            return items[-safe_limit:]

    def build_memory_bootstrap(
        self,
        room_id: str = "main-ring",
        thread_id: Optional[str] = None,
        target_participant_id: Optional[str] = None,
        recent_messages_limit: int = 10,
    ) -> dict:
        room = validate_identifier(room_id, "room_id")
        tid = validate_identifier(thread_id, "thread_id") if thread_id else None
        target = (
            validate_identifier(target_participant_id, "target_participant_id")
            if target_participant_id
            else None
        )
        with self._lock:
            mems = self.list_memories(room_id=room, thread_id=tid, limit=200)
            pinned = [m for m in mems if m.get("pinned")]
            recent_msgs = self.list_messages(room_id=room, limit=recent_messages_limit, thread_id=tid)
            active_parts = [
                p["participant_id"]
                for p in self.participants.values()
                if p.get("status") == ParticipantStatus.ACTIVE.value
            ]

            lines = [
                f"[PERSISTENT MEMORY BOOTSTRAP | Room: {room}"
                + (f" | Thread: {tid}" if tid else "")
                + (f" | Target: {target}" if target else "")
                + "]",
                f"Active Systems: {', '.join(active_parts) if active_parts else 'none'}",
                f"Total Stored Memories: {len(mems)} (Pinned: {len(pinned)})",
            ]
            if pinned:
                lines.append("--- Pinned Anchors ---")
                for p in pinned:
                    lines.append(f"* [{p['kind'].upper()}] ({p['author_id']}) {p['summary']}")
            unpinned = [m for m in mems if not m.get("pinned")][-15:]
            if unpinned:
                lines.append("--- Recent Memory Entries ---")
                for u in unpinned:
                    lines.append(f"* [{u['kind']}] ({u['author_id']}) {u['summary']}")
            if recent_msgs:
                lines.append("--- Recent Ring Messages ---")
                for msg in recent_msgs:
                    lines.append(f"* {msg['author_id']}: {msg['content']}")

            return {
                "room_id": room,
                "thread_id": tid,
                "target_participant_id": target,
                "memory_count": len(mems),
                "pinned_count": len(pinned),
                "bootstrap_text": "\n".join(lines),
                "generated_at": utc_now_iso(),
            }

    def build_relay_packet(
        self,
        message_id: str,
        target_participant_id: str,
        include_pinned_memories: bool = True,
    ) -> Optional[RelayPacket]:
        mid = validate_identifier(message_id, "message_id")
        target = validate_identifier(target_participant_id, "target_participant_id")
        with self._lock:
            msg = next((m for m in self.messages if m["message_id"] == mid), None)
            if not msg:
                return None
            attached = [
                dict(self.artifacts[aid]) for aid in msg["artifact_ids"] if aid in self.artifacts
            ]
            relevant_memories: list[dict] = []
            if include_pinned_memories:
                relevant_memories = [
                    dict(m)
                    for m in self.memories
                    if m.get("room_id") == msg["room_id"]
                    and (
                        m.get("pinned") is True
                        or (msg.get("thread_id") and m.get("thread_id") == msg.get("thread_id"))
                    )
                ][-10:]

            header = (
                f"[RING RELAY | Room: {msg['room_id']} | "
                f"From: {msg['author_id']} ({msg['author_platform']}) | "
                f"Mode: {msg['connection_mode_used']}]\n"
            )
            if msg.get("thread_id"):
                header += f"[THREAD: {msg['thread_id']}]\n"
            if msg.get("challenge_target_id"):
                header += f"[CHALLENGE TARGET: {msg['challenge_target_id']}]\n"

            mem_block = ""
            if relevant_memories:
                mem_lines = [
                    f"- [{m['kind']}] {m['summary']}" for m in relevant_memories
                ]
                mem_block = "\n[PERSISTENT CONTEXT]\n" + "\n".join(mem_lines) + "\n"

            return RelayPacket(
                target_participant_id=target,
                ring_message_id=msg["message_id"],
                room_id=msg["room_id"],
                payload_text=f"{header}{mem_block}\n{msg['content']}",
                attached_artifacts=attached,
                included_memories=relevant_memories,
            )


def _attach_lifecycle_methods() -> None:
    def supersede_memory(
        self: RingStore,
        old_memory_id: str,
        author_id: str,
        new_summary: str,
        kind: Optional[MemoryKind | str] = None,
        pinned: Optional[bool] = None,
    ) -> Optional[dict]:
        old_id = validate_identifier(old_memory_id, "old_memory_id")
        aid = validate_identifier(author_id, "author_id")
        with self._lock:
            target = next((m for m in self.memories if m.get("memory_id") == old_id), None)
            if not target:
                return None
            resolved_kind = (
                kind.value
                if isinstance(kind, MemoryKind)
                else (str(kind) if kind else target.get("kind", MemoryKind.DECISION.value))
            )
            req = MemoryEntryCreate(
                author_id=aid,
                summary=new_summary,
                kind=resolved_kind,
                room_id=target.get("room_id", "main-ring"),
                thread_id=target.get("thread_id"),
                project_id=target.get("project_id"),
                tags=list(target.get("tags", [])),
                pinned=target.get("pinned", False) if pinned is None else bool(pinned),
                source_message_id=target.get("source_message_id"),
            )
            replacement = self.commit_memory(req)
            replacement["supersedes_id"] = old_id
            target["superseded_by_id"] = replacement["memory_id"]
            target["pinned"] = False
            self._append_journal(
                "memory_superseded",
                {"old_memory_id": old_id, "new_memory_id": replacement["memory_id"]},
            )
            self._save_state()
            return dict(replacement)

    def compact_memories(
        self: RingStore,
        author_id: str,
        room_id: str = "main-ring",
        thread_id: Optional[str] = None,
        pin_checkpoint: bool = True,
    ) -> dict:
        aid = validate_identifier(author_id, "author_id")
        room = validate_identifier(room_id, "room_id")
        tid = validate_identifier(thread_id, "thread_id") if thread_id else None
        with self._lock:
            candidates = [
                m
                for m in self.memories
                if m.get("room_id") == room
                and (tid is None or m.get("thread_id") == tid)
                and not m.get("pinned")
                and not m.get("superseded_by_id")
            ]
            if not candidates:
                return {
                    "compacted_count": 0,
                    "checkpoint": None,
                    "room_id": room,
                    "thread_id": tid,
                }
            highlights = [f"[{c['kind']}] {c['summary']}" for c in candidates[-20:]]
            compacted_summary = (
                f"Compacted {len(candidates)} memory entries in '{room}'"
                + (f" (thread '{tid}')" if tid else "")
                + ": "
                + " | ".join(highlights)
            )[:3900]
            checkpoint = self.commit_memory(
                MemoryEntryCreate(
                    author_id=aid,
                    summary=compacted_summary,
                    kind=MemoryKind.CHECKPOINT,
                    room_id=room,
                    thread_id=tid,
                    tags=["compacted", "checkpoint"],
                    pinned=pin_checkpoint,
                )
            )
            for c in candidates:
                c["compacted_into_id"] = checkpoint["memory_id"]
            self._append_journal(
                "memories_compacted",
                {
                    "checkpoint_id": checkpoint["memory_id"],
                    "compacted_count": len(candidates),
                    "room_id": room,
                    "thread_id": tid,
                },
            )
            self._save_state()
            return {
                "compacted_count": len(candidates),
                "checkpoint": dict(checkpoint),
                "room_id": room,
                "thread_id": tid,
            }

    def verify_journal(self: RingStore) -> dict:
        with self._lock:
            if not self.journal_file.exists():
                return {"exists": False, "valid_events": 0, "corrupt_lines": 0, "healthy": True}
            valid = 0
            corrupt = 0
            last_event_at = None
            for line in self.journal_file.read_text(encoding="utf-8").splitlines():
                if not line.strip():
                    continue
                try:
                    evt = json.loads(line)
                    if isinstance(evt, dict) and "event_type" in evt:
                        valid += 1
                        last_event_at = evt.get("recorded_at")
                    else:
                        corrupt += 1
                except json.JSONDecodeError:
                    corrupt += 1
            return {
                "exists": True,
                "valid_events": valid,
                "corrupt_lines": corrupt,
                "last_event_at": last_event_at,
                "healthy": corrupt == 0,
            }

    RingStore.supersede_memory = supersede_memory
    RingStore.compact_memories = compact_memories
    RingStore.verify_journal = verify_journal


_attach_lifecycle_methods()


def _attach_journal_replay() -> None:
    def rebuild_from_journal(self: RingStore) -> dict:
        with self._lock:
            if not self.journal_file.exists():
                return {"replayed_events": 0, "restored": False, "reason": "journal_missing"}

            participants: dict[str, dict] = {}
            projects: dict[str, dict] = {}
            artifacts: dict[str, dict] = {}
            messages: list[dict] = []
            memories: list[dict] = []
            replayed = 0

            for line in self.journal_file.read_text(encoding="utf-8").splitlines():
                if not line.strip():
                    continue
                try:
                    evt = json.loads(line)
                except json.JSONDecodeError:
                    continue
                etype = evt.get("event_type")
                payload = evt.get("payload")
                if not isinstance(payload, dict):
                    continue

                replayed += 1
                if isinstance(evt.get("event_id"), str):
                    self.last_event_id = evt["event_id"]
                if etype in ("participant_registered", "participant_approval_updated"):
                    pid = payload.get("participant_id")
                    if pid:
                        participants[pid] = dict(payload)
                elif etype == "project_created":
                    proj_id = payload.get("project_id")
                    if proj_id:
                        projects[proj_id] = dict(payload)
                elif etype == "artifact_saved":
                    art_id = payload.get("artifact_id")
                    if art_id:
                        artifacts[art_id] = dict(payload)
                        proj_id = payload.get("project_id")
                        if proj_id and proj_id in projects:
                            art_list = projects[proj_id].setdefault("artifact_ids", [])
                            if art_id not in art_list:
                                art_list.append(art_id)
                elif etype == "message_posted":
                    messages.append(dict(payload))
                elif etype == "memory_committed":
                    memories.append(dict(payload))
                elif etype == "memory_superseded":
                    old_id = payload.get("old_memory_id")
                    new_id = payload.get("new_memory_id")
                    for m in memories:
                        if m.get("memory_id") == old_id:
                            m["superseded_by_id"] = new_id
                            m["pinned"] = False
                elif etype == "memories_compacted":
                    cp_id = payload.get("checkpoint_id")
                    room = payload.get("room_id")
                    tid = payload.get("thread_id")
                    for m in memories:
                        if (
                            m.get("memory_id") != cp_id
                            and m.get("room_id") == room
                            and (tid is None or m.get("thread_id") == tid)
                            and not m.get("pinned")
                            and not m.get("superseded_by_id")
                        ):
                            m["compacted_into_id"] = cp_id

            self.participants = participants
            self.projects = projects
            self.artifacts = artifacts
            self.messages = messages
            self.memories = memories
            self._save_state()
            return {
                "replayed_events": replayed,
                "restored": True,
                "participants": len(self.participants),
                "projects": len(self.projects),
                "artifacts": len(self.artifacts),
                "messages": len(self.messages),
                "memories": len(self.memories),
            }

    RingStore.rebuild_from_journal = rebuild_from_journal


_attach_journal_replay()
