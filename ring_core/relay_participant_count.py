def participant_mode_counts(participants: dict[str, dict]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for _, rec in participants.items():
        if not isinstance(rec, dict):
            continue
        mode = str(rec.get("mode") or "unspecified").strip() or "unspecified"
        counts[mode] = counts.get(mode, 0) + 1
    return dict(sorted(counts.items()))
