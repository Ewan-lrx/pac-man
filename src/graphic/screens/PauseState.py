"""PauseState: overlay shown while the game is paused (spec VI.8)."""

from typing import Any, Optional

import pygame

from ...game_loop.GameState import GameState
from .PlayingState import PlayingState

_OPTIONS = ["Resume", "Main Menu"]


class PauseState(GameState):
    """Freezes gameplay (no dt reaches PlayingState) and shows a menu."""

    def __init__(self, playing_state: PlayingState) -> None:
        """Wrap the paused `playing_state` so Resume can return to it as-is."""
        self.playing_state = playing_state
        self.selected = 0

    def handle_key(self, key: str) -> Optional[GameState]:
        if key == "UP":
            self.selected = (self.selected - 1) % len(_OPTIONS)
        elif key == "DOWN":
            self.selected = (self.selected + 1) % len(_OPTIONS)
        elif key == "ENTER":
            if _OPTIONS[self.selected] == "Resume":
                return self.playing_state
            from .MenuState import MenuState
            return MenuState(self.playing_state.config)
        return None

    def update(self, dt: float) -> Optional[GameState]:
        # dt is intentionally never forwarded to playing_state: the game
        # is frozen while paused.
        return None

    def render(self, surface: Any) -> None:
        self.playing_state.render(surface)  # show the frozen game behind the menu

        overlay = pygame.Surface(surface.get_size())
        overlay.set_alpha(180)
        overlay.fill((0, 0, 0))
        surface.blit(overlay, (0, 0))

        font = pygame.font.SysFont(None, 28)
        for i, option in enumerate(_OPTIONS):
            color = (255, 255, 0) if i == self.selected else (200, 200, 200)
            label = font.render(option, False, color)
            surface.blit(label, (20, 120 + i * 32))
