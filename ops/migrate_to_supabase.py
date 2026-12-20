#!/usr/bin/env python3
import json
import os
import sys
from pathlib import Path

PROJECT_ROOT = str(Path(__file__).resolve().parent.parent)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from ring_core.authorization import AuthorizationStore
from ring_core.store import RingStore
from ring_core.supabase_persistence import SupabasePersistence


def main() -> None:
    persistence = SupabasePersistence.from_env()
    if not persistence:
        raise RuntimeError("Set SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY before migration.")
    if (
        persistence.load_snapshot()
        or persistence.load_journal()
        or persistence.load_authorization()
    ):
        raise RuntimeError("Supabase already contains ring data; refusing to merge local state.")

    data_dir = Path(os.environ.get("RING_DATA_DIR", str(Path.cwd()))).resolve()
    store = RingStore(base_dir=data_dir, persistence=persistence)
    auth = AuthorizationStore(data_dir / "ring_authorization.json", persistence=persistence)
    print(
        json.dumps(
            {
                "migrated": True,
                "participants": len(store.participants),
                "projects": len(store.projects),
                "artifacts": len(store.artifacts),
                "messages": len(store.messages),
                "memories": len(store.memories),
                "authorization_grants": len(auth.grants),
                "journal_events": len(persistence.load_journal()),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
