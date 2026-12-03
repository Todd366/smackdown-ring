# Smackdown Ring Relay & Handoff Workflow

1. Register systems and approve via `/join` or `POST /participants/register` + `POST /participants/{id}/approve`.
2. Commit durable memories via `POST /memory` or `relay_cli.py remember --pin`.
3. Post ring messages via `POST /ring/messages` and build relay packets via `GET /relay/{msg_id}/target/{target_id}`.
4. Generate session handoff briefings with `ops/build_handoff.py` or `GET /memory/bootstrap`.
