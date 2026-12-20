"""Small Supabase REST client for durable ring snapshots, journal, and artifacts."""
from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode, urlsplit
from urllib.request import Request, urlopen


class SupabasePersistence:
    def __init__(self, project_url: str, service_role_key: str):
        parsed = urlsplit(project_url)
        local_http = parsed.scheme == "http" and parsed.hostname in {
            "localhost",
            "127.0.0.1",
            "::1",
        }
        if (
            (parsed.scheme != "https" and not local_http)
            or not parsed.hostname
            or parsed.username
            or parsed.password
            or parsed.path not in ("", "/")
            or parsed.query
            or parsed.fragment
        ):
            raise ValueError("SUPABASE_URL must be an HTTPS project origin.")
        self.project_url = project_url.rstrip("/")
        self.service_role_key = service_role_key

    @classmethod
    def from_env(cls) -> SupabasePersistence | None:
        project_url = os.environ.get("SUPABASE_URL", "").strip()
        service_role_key = os.environ.get("SUPABASE_SERVICE_ROLE_KEY", "").strip()
        if not project_url and not service_role_key:
            return None
        if not project_url or not service_role_key:
            raise RuntimeError("Both SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY must be configured.")
        return cls(project_url, service_role_key)

    def _request(
        self,
        method: str,
        path: str,
        *,
        body: bytes | None = None,
        content_type: str = "application/json",
        extra_headers: dict[str, str] | None = None,
    ) -> bytes:
        headers = {
            "apikey": self.service_role_key,
            "Authorization": f"Bearer {self.service_role_key}",
            "Content-Type": content_type,
        }
        if extra_headers:
            headers.update(extra_headers)
        request = Request(
            f"{self.project_url}{path}",
            data=body,
            headers=headers,
            method=method,
        )
        try:
            with urlopen(request, timeout=30) as response:
                return response.read()
        except HTTPError as exc:
            detail = exc.read(512).decode("utf-8", errors="replace")
            raise RuntimeError(
                f"Supabase request failed with HTTP {exc.code}: {detail or 'no response body'}"
            ) from None
        except URLError as exc:
            raise RuntimeError(f"Supabase request failed: {exc.reason}") from None

    @staticmethod
    def _json_body(value: object) -> bytes:
        return json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode("utf-8")

    def load_snapshot(self) -> dict | None:
        query = urlencode({"id": "eq.main", "select": "snapshot_text,checksum"})
        raw = self._request("GET", f"/rest/v1/ring_runtime_state?{query}")
        rows = json.loads(raw.decode("utf-8"))
        return rows[0] if rows else None

    def save_snapshot(self, snapshot_text: str, checksum: str) -> None:
        self._request(
            "POST",
            "/rest/v1/ring_runtime_state?on_conflict=id",
            body=self._json_body(
                {
                    "id": "main",
                    "snapshot_text": snapshot_text,
                    "checksum": checksum,
                    "updated_at": datetime.now(timezone.utc).isoformat(),
                }
            ),
            extra_headers={"Prefer": "resolution=merge-duplicates,return=minimal"},
        )

    def load_journal(self) -> list[dict]:
        records: list[dict] = []
        page_size = 1000
        start = 0
        query = urlencode(
            {"select": "event_id,event_type,recorded_at,payload", "order": "sequence.asc"}
        )
        while True:
            page = self._request(
                "GET",
                f"/rest/v1/ring_journal?{query}",
                extra_headers={
                    "Range-Unit": "items",
                    "Range": f"{start}-{start + page_size - 1}",
                },
            )
            rows = json.loads(page.decode("utf-8"))
            records.extend(rows)
            if len(rows) < page_size:
                return records
            start += page_size

    def append_journal(self, record: dict) -> None:
        self._request(
            "POST",
            "/rest/v1/ring_journal",
            body=self._json_body(record),
            extra_headers={"Prefer": "return=minimal"},
        )

    def load_authorization(self) -> dict | None:
        query = urlencode({"id": "eq.main", "select": "payload"})
        raw = self._request("GET", f"/rest/v1/ring_authorization_state?{query}")
        rows = json.loads(raw.decode("utf-8"))
        return rows[0]["payload"] if rows else None

    def save_authorization(self, payload: dict) -> None:
        self._request(
            "POST",
            "/rest/v1/ring_authorization_state?on_conflict=id",
            body=self._json_body(
                {
                    "id": "main",
                    "payload": payload,
                    "updated_at": datetime.now(timezone.utc).isoformat(),
                }
            ),
            extra_headers={"Prefer": "resolution=merge-duplicates,return=minimal"},
        )

    def upload_artifact(self, storage_key: str, content: bytes, content_type: str) -> None:
        object_path = quote(f"ring-artifacts/{storage_key}", safe="/")
        self._request(
            "POST",
            f"/storage/v1/object/{object_path}",
            body=content,
            content_type=content_type,
            extra_headers={"x-upsert": "true"},
        )

    def download_artifact(self, storage_key: str) -> bytes:
        object_path = quote(f"ring-artifacts/{storage_key}", safe="/")
        return self._request("GET", f"/storage/v1/object/{object_path}")
