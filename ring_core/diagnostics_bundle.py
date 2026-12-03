from ring_core.models import utc_now_iso


def assemble_diagnostics(health: dict, memory_stats_dict: dict, journal_summary_dict: dict) -> dict:
    return {
        "generated_at": utc_now_iso(),
        "health": health,
        "memory_stats": memory_stats_dict,
        "journal_summary": journal_summary_dict,
    }
