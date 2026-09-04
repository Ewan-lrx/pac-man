from abc import ABC, abstractmethod
from typing import Any, Optional

class GameState(ABC):
    @abstractmethod
    def handle_key(self, key: str) -> Optional["GameState"]:
        """
        React to a key being press.
        Return a new GameState to transition or None to
        stay on the current screen.
        """
        raise NotImplementedError

    @abstractmethod
    def update(self, df: float) -> Optional["GameState"]:
        """
        Advance the screen by dt seconds (called every frame)
        Return a new GameState to transition or None to
        stay on the current screen.
        """
        raise NotImplementedError

    @abstractmethod
    def render(self, surface: Any) -> None:
        """
        Draw this screen onto surface
        """
        raise NotImplementedError

