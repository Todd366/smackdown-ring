def summarize_delivery_results(results: list[dict]) -> dict:
    total = len(results)
    ok = sum(1 for r in results if r.get("ok") or r.get("status") in ("ok", "delivered", "sent"))
    failed = total - ok
    return {"total": total, "succeeded": ok, "failed": failed}
