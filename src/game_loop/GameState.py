"""GameState: common interface for every screen (menu, playing, pause...).

Deliberately graphics-library-agnostic: `render` takes `Any` rather
than a pygame.Surface, so this file (and the Engine that uses it)
never needs to import pygame.
"""

from abc import ABC, abstractmethod
from typing import Any, Optional


class GameState(ABC):
    """One screen of the game (menu, playing, pause, game over...)."""

    @abstractmethod
    def handle_key(self, key: str) -> Optional["GameState"]:
        """React to a key press (e.g. "UP", "ENTER", "ESCAPE").

        Return a new GameState to transition to it, or None to stay on
        the current screen.
        """
        raise NotImplementedError

    @abstractmethod
    def update(self, dt: float) -> Optional["GameState"]:
        """Advance this screen by `dt` seconds (called every frame).

        Return a new GameState to transition to it, or None to stay.
        """
        raise NotImplementedError

    @abstractmethod
    def render(self, surface: Any) -> None:
        """Draw this screen onto `surface`."""
        raise NotImplementedError
