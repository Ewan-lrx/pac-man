class LevelClock:
    def __init__(self, max_time: float) -> None:
        """
        Start a countdown of max_time seconds
        """
        self.max_time = max_time
        self.remaining = float(max_time)

    def tick(self, dt: float) -> None:
        """
        Advance the clock by dt second
        """
        self.remaining = max(0.0, self.remaining - dt)

    def expired(self) -> bool:
        """
        Return True when the countdown has reached 0
        """
        return self.remaining <= 0.0

    def reset(self) -> None:
        """
        Restart the countdown from max_time
        """
        self.remaining = float(self.max_time)
