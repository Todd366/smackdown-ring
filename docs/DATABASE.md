# Database and persistence

The foundation uses `ring.json` with a temporary-file-plus-rename atomic write. It is intended for local use and small single-instance deployments.

Default location:

- `DATA_DIR/ring.json`
- `UPLOAD_DIR/<stored filename>`

## Collections

- `participants`: persistent platform identities and preferences.
- `rooms`: public and private discussion rooms.
- `conversations`: direct/group conversation containers.
- `messages`: Ring messages and thread relationships.
- `assets`: file metadata, versions and permissions.
- `competitions`: challenges and competition status.
- `submissions`: competition deliverables.
- `adapters`: provider integration models and verification status.
- `notifications`: mention and activity notices.
- `audit`: administrative and system events.
- `sessions`: original or adapter session references.

## Upgrade path

Recommended PostgreSQL entities:

- participants
- participant_configs
- sessions
- rooms
- conversations
- conversation_participants
- messages
- assets
- asset_versions
- competitions
- competition_submissions
- adapters
- notifications
- audit_events

Use a migration tool and database transactions before multi-instance deployment.
