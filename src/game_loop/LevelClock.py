"""LevelClock: tracks the remaining time for the current level.

Pure Python, with no dependency on pygame or any graphics library, so
it can be unit-tested exactly like GameManager (no window required).
"""


class LevelClock:
    """Counts down from `max_time` seconds to zero."""

    def __init__(self, max_time: float) -> None:
        """Start a countdown of `max_time` seconds."""
        self.max_time = max_time
        self.remaining = float(max_time)

    def tick(self, dt: float) -> None:
        """Advance the clock by `dt` seconds (never below zero)."""
        self.remaining = max(0.0, self.remaining - dt)

    def is_expired(self) -> bool:
        """Return True once the countdown has reached zero."""
        return self.remaining <= 0.0

    def reset(self) -> None:
        """Restart the countdown from `max_time`."""
        self.remaining = float(self.max_time)
