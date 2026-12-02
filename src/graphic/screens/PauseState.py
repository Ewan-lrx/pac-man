from typing import Any, Optional
import pygame
from ...game_loop.GameState import GameState
from .PlayingState import PlayingState
_OPTIONS = ["Resume", "Main Menu",
            "", "Cheats",
            "F: toggle ghost freeze",
            "T: pause/unpause the timer",
            "L: add 1 life to the player",
            "I: toggle invulnerability",
            "N: skip the current level",]


class PauseState(GameState):
    def __init__(self, playing_state: PlayingState) -> None:
        """
        Wrap the paused `playing_state` so Resume can return to it as-is.
        """
        self.playing_state = playing_state
        self.selected = 0

    def handle_key(self, key: str) -> Optional[GameState]:
        """
        Move the selection and validate it with ENTER.

        Returns:
            The paused PlayingState on "Resume", a new MenuState on
            "Main Menu", None otherwise.
        """
        if key == "UP":
            self.selected = (self.selected - 1) % len(_OPTIONS)
        elif key == "DOWN":
            self.selected = (self.selected + 1) % len(_OPTIONS)
        elif key == "ENTER":
            if _OPTIONS[self.selected] == "Resume":
                return self.playing_state
            elif _OPTIONS[self.selected] == "Main Menu":
                from .MenuState import MenuState
                return MenuState(self.playing_state.config)
        return None

    def update(self, dt: float) -> Optional[GameState]:
        """
        Do nothing: the game is frozen while paused.

        Returns:
            None: the pause only ends on a key press.
        """
        return None

    def render(self, surface: Any) -> None:
        """
        Draw the frozen game dimmed, with the pause options on top.
        """
        self.playing_state.render(surface)
        overlay = pygame.Surface(surface.get_size())
        overlay.set_alpha(180)
        overlay.fill((0, 0, 0))
        surface.blit(overlay, (0, 0))
        font = pygame.font.SysFont(None, 28)
        for i, option in enumerate(_OPTIONS):
            color = (255, 255, 0) if i == self.selected else (200, 200, 200)
            label = font.render(option, False, color)
            surface.blit(label, (20, 120 + i * 32))
