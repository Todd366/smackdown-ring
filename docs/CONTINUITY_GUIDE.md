# Smackdown Ring Multi-Session Continuity Guide

- Pin critical decisions and rules so new sessions receive them immediately via bootstrap and handoff packs.
- Use supersession when rules evolve so stale instructions never conflict with current invariants.
- Run `ops/metrics_dump.py` and `ops/verify_ring.sh` regularly to confirm state and journal health.
