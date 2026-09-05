"""VictoryState: shown when the player clears every pacgum (spec VI.8).

Currently triggers after any single level is completed. Chaining to
the next level instead of going straight back to the menu is a
natural extension once level progression (spec VI.7) is implemented.
"""

from typing import Any, Dict, Optional

import pygame

from ...game_loop.GameState import GameState

# TODO: same as GameOverState — hook the highscore name entry here
# once that module exists (spec V.5 / VI.7).


class VictoryState(GameState):
    """Displays the final score, then returns to the main menu."""

    def __init__(self, score: int, config: Dict[str, Any]) -> None:
        """Remember the run's `score` and the original `config`."""
        self.score = score
        self.config = config

    def handle_key(self, key: str) -> Optional[GameState]:
        if key == "ENTER":
            from .MenuState import MenuState
            return MenuState(self.config)
        return None

    def update(self, dt: float) -> Optional[GameState]:
        return None

    def render(self, surface: Any) -> None:
        surface.fill((0, 25, 0))
        font = pygame.font.SysFont(None, 32)
        lines = ["YOU WIN!", f"Final score: {self.score}", "Press ENTER for the menu"]
        for i, line in enumerate(lines):
            label = font.render(line, False, (255, 255, 255))
            surface.blit(label, (20, 60 + i * 36))
