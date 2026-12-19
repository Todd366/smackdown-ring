# Smackdown Ring v3 — Security Foundation Release

This release hardens the existing persistent hub without changing its storage schema or deliberately replacing runtime data.

## Included

- Localhost-only default listener, including the Termux start script.
- Fail-closed administrative authorization when `RING_ADMIN_TOKEN` is missing.
- DOM-safe dashboard rendering for participant IDs, message metadata, and message content.
- Removal of absolute workspace paths from project file-list responses.
- Additional browser response security headers.
- Data-preserving upgrade script and expanded security regression tests.

## Upgrade

Stop the currently running Ring process. Extract this release archive, then run:

```bash
bash /path/to/extracted/smackdown-ring/ops/apply_v3_upgrade.sh "$HOME/smackdown-ring"
cd "$HOME/smackdown-ring"
bash ops/verify_ring.sh
```

The installer creates a timestamped full backup before copying application code. It does not overwrite the existing `.env`, state journal, state snapshot, uploads, project workspaces, backups, or virtual environment.

## Start

```bash
cd "$HOME/smackdown-ring"
export RING_HOST="127.0.0.1"
export RING_ADMIN_TOKEN="your-long-random-secret"
bash ops/start_ring.sh
```

If `RING_ADMIN_TOKEN` is not configured, participant approval and journal rebuild are intentionally denied. Keep the service on localhost. This release does not yet implement credential-backed participant sessions or room/project-level authorization.
