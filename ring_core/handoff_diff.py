def compare_pin_sets(prev_pins: list[str], next_pins: list[str]) -> dict:
    prev_set = {str(x).strip() for x in prev_pins if str(x).strip()}
    next_set = {str(x).strip() for x in next_pins if str(x).strip()}
    added = sorted(next_set - prev_set)
    dropped = sorted(prev_set - next_set)
    retained = sorted(prev_set & next_set)
    return {
        "added": added,
        "dropped": dropped,
        "retained": retained,
        "changed": bool(added or dropped),
    }
