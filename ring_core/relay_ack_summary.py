def summarize_relay_acks(acks: list[dict]) -> dict:
    total = len(acks)
    acked = sum(1 for a in acks if a.get("acked") or a.get("status") in ("ack", "acked", "ok"))
    pending = total - acked
    return {"total": total, "acked": acked, "pending": pending}
