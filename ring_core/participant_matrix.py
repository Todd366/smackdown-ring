def build_relay_matrix(participant_ids: list[str]) -> list[dict]:
    clean = []
    for pid in participant_ids:
        if isinstance(pid, str) and pid.strip() and pid.strip() not in clean:
            clean.append(pid.strip())
    edges: list[dict] = []
    for src in clean:
        for dst in clean:
            if src != dst:
                edges.append({"from": src, "to": dst})
    return edges
