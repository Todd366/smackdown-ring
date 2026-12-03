from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
import re
from typing import Optional


_ID_RE = re.compile(r"^[A-Za-z0-9._:-]{1,64}$")


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class ValidationError(ValueError):
    """Raised when incoming domain data violates institutional invariants."""


def validate_identifier(value: str, field_name: str) -> str:
    if not isinstance(value, str) or not _ID_RE.match(value.strip()):
        raise ValidationError(
            f"Invalid {field_name}: must match [A-Za-z0-9._:-] (1-64 chars)."
        )
    return value.strip()


def validate_non_empty_text(value: str, field_name: str, max_len: int = 16000) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f"{field_name} must be a non-empty string.")
    if len(value) > max_len:
        raise ValidationError(f"{field_name} exceeds maximum length of {max_len}.")
    return value


class ConnectionMode(str, Enum):
    OFFICIAL_INTEGRATION = "official_integration"
    API_REPLICA = "api_replica"
    MANUAL_RELAY = "manual_relay"
    BROWSER_MEDIATED = "browser_mediated"


class ParticipantStatus(str, Enum):
    PENDING_APPROVAL = "pending_approval"
    ACTIVE = "active"
    SUSPENDED = "suspended"


class MemoryKind(str, Enum):
    FACT = "fact"
    DECISION = "decision"
    RULE = "rule"
    CHECKPOINT = "checkpoint"
    CHALLENGE_OUTCOME = "challenge_outcome"


@dataclass
class ParticipantRegisterRequest:
    participant_id: str
    platform_name: str
    model_info: Optional[str] = None
    session_ref: Optional[str] = None
    connection_mode: ConnectionMode = ConnectionMode.MANUAL_RELAY
    execution_env: str = "external-native-sandbox"
    capabilities: list[str] = field(default_factory=list)
    accepts_challenges: bool = True
    shares_workspace_by_default: bool = False
    notes: Optional[str] = None

    def __post_init__(self) -> None:
        self.participant_id = validate_identifier(self.participant_id, "participant_id")
        self.platform_name = validate_non_empty_text(self.platform_name, "platform_name", 120)
        self.execution_env = validate_non_empty_text(self.execution_env, "execution_env", 120)
        if isinstance(self.connection_mode, str):
            self.connection_mode = ConnectionMode(self.connection_mode)


@dataclass
class ParticipantApprovalRequest:
    approve: bool = True
    session_ref: Optional[str] = None
    connection_mode: Optional[ConnectionMode] = None

    def __post_init__(self) -> None:
        if not isinstance(self.approve, bool):
            raise ValidationError("approve must be a boolean.")
        if isinstance(self.connection_mode, str):
            self.connection_mode = ConnectionMode(self.connection_mode)


@dataclass
class RingMessageCreate:
    author_id: str
    content: str
    room_id: str = "main-ring"
    thread_id: Optional[str] = None
    source_session_ref: Optional[str] = None
    connection_mode_used: Optional[ConnectionMode] = None
    challenge_target_id: Optional[str] = None
    artifact_ids: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.author_id = validate_identifier(self.author_id, "author_id")
        self.room_id = validate_identifier(self.room_id, "room_id")
        self.content = validate_non_empty_text(self.content, "content", 16000)
        if self.thread_id:
            self.thread_id = validate_identifier(self.thread_id, "thread_id")
        if self.challenge_target_id:
            self.challenge_target_id = validate_identifier(
                self.challenge_target_id, "challenge_target_id"
            )
        self.artifact_ids = [
            validate_identifier(aid, "artifact_id") for aid in self.artifact_ids
        ]
        if isinstance(self.connection_mode_used, str):
            self.connection_mode_used = ConnectionMode(self.connection_mode_used)


@dataclass
class MemoryEntryCreate:
    author_id: str
    summary: str
    kind: MemoryKind = MemoryKind.FACT
    room_id: str = "main-ring"
    thread_id: Optional[str] = None
    project_id: Optional[str] = None
    tags: list[str] = field(default_factory=list)
    pinned: bool = False
    source_message_id: Optional[str] = None

    def __post_init__(self) -> None:
        self.author_id = validate_identifier(self.author_id, "author_id")
        self.room_id = validate_identifier(self.room_id, "room_id")
        self.summary = validate_non_empty_text(self.summary, "summary", 4000)
        if isinstance(self.kind, str):
            self.kind = MemoryKind(self.kind)
        if self.thread_id:
            self.thread_id = validate_identifier(self.thread_id, "thread_id")
        if self.project_id:
            self.project_id = validate_identifier(self.project_id, "project_id")
        if self.source_message_id:
            self.source_message_id = validate_identifier(
                self.source_message_id, "source_message_id"
            )
        self.tags = [
            validate_identifier(t.strip().lower(), "tag")
            for t in self.tags
            if isinstance(t, str) and t.strip()
        ]
        if not isinstance(self.pinned, bool):
            raise ValidationError("pinned must be a boolean.")


@dataclass
class ProjectCreate:
    title: str
    owner_id: str
    description: Optional[str] = None
    built_in_external_sandbox: bool = True
    room_id: str = "main-ring"

    def __post_init__(self) -> None:
        self.title = validate_non_empty_text(self.title, "title", 160)
        self.owner_id = validate_identifier(self.owner_id, "owner_id")
        self.room_id = validate_identifier(self.room_id, "room_id")


@dataclass
class RelayPacket:
    target_participant_id: str
    ring_message_id: str
    room_id: str
    payload_text: str
    attached_artifacts: list[dict] = field(default_factory=list)
    included_memories: list[dict] = field(default_factory=list)
    untrusted_external_content: bool = True
    generated_at: str = field(default_factory=utc_now_iso)

    def to_dict(self) -> dict:
        return {
            "target_participant_id": self.target_participant_id,
            "ring_message_id": self.ring_message_id,
            "room_id": self.room_id,
            "payload_text": self.payload_text,
            "attached_artifacts": self.attached_artifacts,
            "included_memories": self.included_memories,
            "untrusted_external_content": self.untrusted_external_content,
            "generated_at": self.generated_at,
        }
