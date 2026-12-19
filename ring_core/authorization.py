"""Central, fail-closed role and scoped permission engine for Smackdown Ring."""
from __future__ import annotations
import json
import threading
from pathlib import Path
from uuid import uuid4
from ring_core.models import utc_now_iso, ValidationError

ROLES = {"founder", "institutional_steward", "system_admin", "project_manager", "participant", "observer"}
ROLE_PERMISSIONS = {
    "founder": {"*"},
    "institutional_steward": {"governance.read", "governance.manage", "memory.read", "memory.write", "message.read", "message.write", "project.manage", "artifact.manage", "role.assign_non_reserved"},
    "system_admin": {"system.manage", "system.audit", "participant.manage", "memory.read", "message.read", "project.read", "artifact.read"},
    "project_manager": {"project.read", "project.manage", "memory.read", "memory.write", "message.read", "message.write", "artifact.read", "artifact.manage"},
    "participant": {"memory.read", "memory.write", "message.read", "message.write", "project.read", "artifact.read"},
    "observer": {"memory.read", "message.read", "project.read", "artifact.read"},
}
RESERVED = {"founder", "institutional_steward"}

class AuthorizationStore:
    def __init__(self, path: Path, persistence=None):
        self.path = Path(path)
        self.persistence = persistence
        self.lock = threading.RLock()
        self.grants = []
        self.audit = []
        self._load()

    def _load(self):
        if self.persistence:
            data = self.persistence.load_authorization()
            if data is not None:
                if not isinstance(data, dict):
                    raise RuntimeError("Supabase authorization state is invalid")
                self._set_state(data)
                self._write_local()
                return
        if self.path.exists():
            try:
                data = json.loads(self.path.read_text(encoding="utf-8"))
                if isinstance(data, dict):
                    self._set_state(data)
                    if self.persistence:
                        self.persistence.save_authorization(
                            {"version": 1, "grants": self.grants, "audit": self.audit}
                        )
            except (OSError, ValueError):
                raise RuntimeError("Authorization state is unreadable; refusing to start with empty permissions")

    def _set_state(self, data):
        self.grants = data.get("grants", []) if isinstance(data.get("grants", []), list) else []
        self.audit = data.get("audit", []) if isinstance(data.get("audit", []), list) else []

    def _write_local(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_name(self.path.name + ".tmp")
        tmp.write_text(json.dumps({"version": 1, "grants": self.grants, "audit": self.audit}, indent=2), encoding="utf-8")
        tmp.replace(self.path)

    def _save(self):
        payload = {"version": 1, "grants": self.grants, "audit": self.audit}
        self._write_local()
        if self.persistence:
            self.persistence.save_authorization(payload)

    def bootstrap_founder(self, participant_id: str):
        if not participant_id: return
        with self.lock:
            existing = [g for g in self.grants if g.get("participant_id") == participant_id and g.get("role") == "founder" and g.get("active", True)]
            if not existing:
                self.grants.append({"grant_id": "grt-" + uuid4().hex[:12], "participant_id": participant_id, "role": "founder", "scope_type": "global", "scope_id": "*", "active": True, "granted_by": "bootstrap_environment", "created_at": utc_now_iso()})
                self.audit.append({"event_id": "auth-" + uuid4().hex[:12], "action": "founder_bootstrapped", "actor": "bootstrap_environment", "target": participant_id, "at": utc_now_iso()})
                self._save()

    def role_for(self, participant_id: str, scope_type="global", scope_id="*"):
        with self.lock:
            matches = [g for g in self.grants if g.get("participant_id") == participant_id and g.get("active", True) and (g.get("scope_type") == scope_type and g.get("scope_id") == scope_id or g.get("scope_type") == "global" and g.get("scope_id") == "*")]
            return matches[-1]["role"] if matches else "participant"

    def allowed(self, participant_id: str, permission: str, scope_type="global", scope_id="*") -> bool:
        role = self.role_for(participant_id, scope_type, scope_id)
        perms = ROLE_PERMISSIONS.get(role, set())
        return "*" in perms or permission in perms

    def assign(self, actor: str, target: str, role: str, scope_type="global", scope_id="*"):
        if role not in ROLES: raise ValidationError("Unknown role")
        if scope_type not in {"global", "project", "room", "artifact"}: raise ValidationError("Invalid scope_type")
        if not isinstance(scope_id, str) or not scope_id or len(scope_id) > 160: raise ValidationError("Invalid scope_id")
        with self.lock:
            if self.role_for(actor) != "founder": raise PermissionError("Only the founder may assign institutional roles")
            if not target or len(target) > 128: raise ValidationError("Invalid participant_id")
            if target == actor: raise PermissionError("Founder cannot replace or downgrade their own reserved role")
            if role == "founder": raise PermissionError("Founder role cannot be delegated or reassigned")
            grant = {"grant_id": "grt-" + uuid4().hex[:12], "participant_id": target, "role": role, "scope_type": scope_type, "scope_id": scope_id, "active": True, "granted_by": actor, "created_at": utc_now_iso()}
            self.grants = [g for g in self.grants if not (g.get("participant_id") == target and g.get("scope_type") == scope_type and g.get("scope_id") == scope_id and g.get("active", True))]
            self.grants.append(grant)
            self.audit.append({"event_id": "auth-" + uuid4().hex[:12], "action": "role_granted", "actor": actor, "target": target, "role": role, "scope_type": scope_type, "scope_id": scope_id, "at": utc_now_iso()})
            self._save()
            return dict(grant)

    def revoke(self, actor: str, grant_id: str):
        with self.lock:
            if self.role_for(actor) != "founder": raise PermissionError("Only the founder may revoke role grants")
            for g in self.grants:
                if g.get("grant_id") == grant_id and g.get("active", True):
                    if g.get("role") == "founder": raise PermissionError("Founder authority cannot be revoked through role management")
                    g["active"] = False
                    self.audit.append({"event_id": "auth-" + uuid4().hex[:12], "action": "role_revoked", "actor": actor, "grant_id": grant_id, "at": utc_now_iso()})
                    self._save(); return dict(g)
            return None

    def record_denial(self, actor, permission, scope_type, scope_id):
        with self.lock:
            self.audit.append({"event_id": "auth-" + uuid4().hex[:12], "action": "permission_denied", "actor": actor or None, "permission": permission, "scope_type": scope_type, "scope_id": scope_id, "at": utc_now_iso()})
            self._save()
