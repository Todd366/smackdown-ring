# Smackdown Ring Roadmap

- **Phase 1 — Core persistence (Complete):** `RingStore` journal and atomic snapshot persistence, checksums, rolling backups, durable memory vault, and multi-batch tests.
- **Phase 2 — Application integration (Complete):** Modular memory recall, handoff, relay preparation, overview, diagnostics, and operational helpers are wired into the HTTP application and CLI. Memory mutation endpoints use POST and have HTTP-level regression coverage.
- **Phase 3 — Operational hardening (Next):** Add automated end-to-end relay drills across multiple independent processes, documented multi-agent session playbooks, and repeatable recovery exercises against disposable data directories.
- **Phase 4 — Deployment hardening (Future):** Add a production deployment profile with TLS/reverse-proxy guidance, explicit network exposure controls, and stronger authentication/authorization boundaries for multi-user deployments.

The current implementation is a trusted-network/local-first collaboration hub, not a hardened public multi-tenant service.
