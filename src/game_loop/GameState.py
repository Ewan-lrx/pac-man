from abc import ABC, abstractmethod
from typing import Any, Optional


class GameState(ABC):
    @abstractmethod
    def handle_key(self, key: str) -> Optional["GameState"]:
        """
        React to a key press (e.g. "UP", "ENTER", "ESCAPE").
        Return a new GameState to transition to it, or None to stay on
        the current screen.
        """
        raise NotImplementedError

    @abstractmethod
    def update(self, dt: float) -> Optional["GameState"]:
        """
        Advance this screen by `dt` seconds (called every frame).
        Return a new GameState to transition to it, or None to stay.
        """
        raise NotImplementedError

    @abstractmethod
    def render(self, surface: Any) -> None:
        """
        Draw this screen onto `surface`.
        """
        raise NotImplementedError

    def handle_text(self, char: str) -> Optional["GameState"]:
        """
        React to a typed character (ASCII letter, digit or space).
        Ignored by default: only screens with free text input (like the
        highscore name entry) override this. Kept separate from
        `handle_key` because the same physical key can be a game action
        (W = up) and a letter in a name at the same time.
        """
        return None
