def collection_sizes(state: dict) -> dict[str, int]:
    return {
        "participants": len(state.get("participants") or {}),
        "projects": len(state.get("projects") or {}),
        "artifacts": len(state.get("artifacts") or {}),
        "messages": len(state.get("messages") or []),
        "memories": len(state.get("memories") or []),
    }
