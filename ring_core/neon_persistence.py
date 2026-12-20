"""Neon PostgreSQL persistence for Smackdown Ring."""
from __future__ import annotations

import os
from datetime import datetime, timezone

import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb


class NeonPersistence:
    """Durable snapshots, journal, authorization state and artifact bytes."""

    def __init__(self, database_url: str):
        if not database_url.startswith(("postgres://", "postgresql://")):
            raise ValueError("DATABASE_URL must be a PostgreSQL connection URI.")
        self.database_url = database_url

    @classmethod
    def from_env(cls) -> "NeonPersistence | None":
        database_url = os.environ.get("DATABASE_URL", "").strip()
        return cls(database_url) if database_url else None

    def _connect(self):
        return psycopg.connect(
            self.database_url,
            connect_timeout=15,
            row_factory=dict_row,
            application_name="smackdown-ring",
        )

    def check(self) -> None:
        with self._connect() as conn:
            conn.execute("SELECT 1")

    def load_snapshot(self) -> dict | None:
        with self._connect() as conn:
            return conn.execute(
                "SELECT snapshot_text, checksum FROM ring_runtime_state WHERE id = 'main'"
            ).fetchone()

    def save_snapshot(self, snapshot_text: str, checksum: str) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO ring_runtime_state (id, snapshot_text, checksum, updated_at)
                VALUES ('main', %s, %s, %s)
                ON CONFLICT (id) DO UPDATE SET
                    snapshot_text = EXCLUDED.snapshot_text,
                    checksum = EXCLUDED.checksum,
                    updated_at = EXCLUDED.updated_at
                """,
                (snapshot_text, checksum, datetime.now(timezone.utc)),
            )

    def load_journal(self) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT event_id, event_type, recorded_at, payload
                FROM ring_journal ORDER BY sequence ASC
                """
            ).fetchall()
        return [
            {
                "event_id": row["event_id"],
                "event_type": row["event_type"],
                "recorded_at": row["recorded_at"].isoformat()
                    if hasattr(row["recorded_at"], "isoformat") else row["recorded_at"],
                "payload": row["payload"],
            }
            for row in rows
        ]

    def append_journal(self, record: dict) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO ring_journal (event_id, event_type, recorded_at, payload)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (event_id) DO NOTHING
                """,
                (
                    record["event_id"],
                    record["event_type"],
                    record["recorded_at"],
                    Jsonb(record["payload"]),
                ),
            )

    def load_authorization(self) -> dict | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT payload FROM ring_authorization_state WHERE id = 'main'"
            ).fetchone()
        return row["payload"] if row else None

    def save_authorization(self, payload: dict) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO ring_authorization_state (id, payload, updated_at)
                VALUES ('main', %s, %s)
                ON CONFLICT (id) DO UPDATE SET
                    payload = EXCLUDED.payload,
                    updated_at = EXCLUDED.updated_at
                """,
                (Jsonb(payload), datetime.now(timezone.utc)),
            )

    def upload_artifact(self, storage_key: str, content: bytes, content_type: str) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO ring_artifacts (storage_key, content_type, content, updated_at)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (storage_key) DO UPDATE SET
                    content_type = EXCLUDED.content_type,
                    content = EXCLUDED.content,
                    updated_at = EXCLUDED.updated_at
                """,
                (storage_key, content_type, content, datetime.now(timezone.utc)),
            )

    def download_artifact(self, storage_key: str) -> bytes:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT content FROM ring_artifacts WHERE storage_key = %s",
                (storage_key,),
            ).fetchone()
        if not row:
            raise RuntimeError("Artifact was not found in Neon storage.")
        return bytes(row["content"])
