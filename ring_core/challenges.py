from dataclasses import dataclass
from typing import Optional

from ring_core.models import utc_now_iso, validate_identifier, validate_non_empty_text


@dataclass
class ChallengeRecord:
    challenge_id: str
    challenger_id: str
    defender_id: str
    topic: str
    room_id: str = "main-ring"
    thread_id: Optional[str] = None
    status: str = "open"
    verdict: Optional[str] = None
    created_at: str = ""
    resolved_at: Optional[str] = None

    def __post_init__(self) -> None:
        self.challenge_id = validate_identifier(self.challenge_id, "challenge_id")
        self.challenger_id = validate_identifier(self.challenger_id, "challenger_id")
        self.defender_id = validate_identifier(self.defender_id, "defender_id")
        self.topic = validate_non_empty_text(self.topic, "topic", 2000)
        self.room_id = validate_identifier(self.room_id, "room_id")
        if self.thread_id:
            self.thread_id = validate_identifier(self.thread_id, "thread_id")
        if not self.created_at:
            self.created_at = utc_now_iso()

    def resolve(self, verdict: str, status: str = "resolved") -> dict:
        self.verdict = validate_non_empty_text(verdict, "verdict", 4000)
        self.status = validate_identifier(status, "status")
        self.resolved_at = utc_now_iso()
        return self.to_dict()

    def to_dict(self) -> dict:
        return {
            "challenge_id": self.challenge_id,
            "challenger_id": self.challenger_id,
            "defender_id": self.defender_id,
            "topic": self.topic,
            "room_id": self.room_id,
            "thread_id": self.thread_id,
            "status": self.status,
            "verdict": self.verdict,
            "created_at": self.created_at,
            "resolved_at": self.resolved_at,
        }
