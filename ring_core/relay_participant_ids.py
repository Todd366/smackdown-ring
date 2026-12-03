def list_participant_ids(participants: dict[str, dict]) -> list[str]:
    ids = [str(k).strip() for k in participants.keys() if str(k).strip()]
    return sorted(ids)
