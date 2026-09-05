"""GameOverState: shown when the player loses all their lives (spec VI.8)."""

from typing import Any, Dict, Optional

import pygame

from ...game_loop.GameState import GameState

# TODO: once the highscore module exists, this is where the player
# should be prompted to enter their name (spec V.5 / VI.7) before
# going back to the menu, instead of returning there directly.


class GameOverState(GameState):
    """Displays the final score, then returns to the main menu."""

    def __init__(self, score: int, config: Dict[str, Any]) -> None:
        """Remember the run's `score` and the original `config`.

        `config` is kept so the menu (and a future game) still has the
        real settings instead of falling back to defaults.
        """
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
        surface.fill((25, 0, 0))
        font = pygame.font.SysFont(None, 32)
        lines = ["GAME OVER", f"Final score: {self.score}", "Press ENTER for the menu"]
        for i, line in enumerate(lines):
            label = font.render(line, False, (255, 255, 255))
            surface.blit(label, (20, 60 + i * 36))
