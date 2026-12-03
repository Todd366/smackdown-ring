import time


class UptimeTracker:
    def __init__(self) -> None:
        self._started_monotonic = time.monotonic()

    def elapsed_seconds(self) -> float:
        return round(max(0.0, time.monotonic() - self._started_monotonic), 3)
