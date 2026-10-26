from typing import Any, Dict, Optional
import pygame
from ...game_loop.GameState import GameState


class GameOverState(GameState):
    def __init__(self, score: int, config: Dict[str, Any]) -> None:
        """
        Remember the run's `score` and the original `config`.
        `config` is kept so the menu (and a future game) still has the
        real settings instead of falling back to defaults.
        """
        self.score = score
        self.config = config

    def handle_key(self, key: str) -> Optional[GameState]:
        if key == "ENTER":
            from .EnterNameState import EnterNameState
            return EnterNameState(self.score, self.config, "GAME OVER")
        return None

    def update(self, dt: float) -> Optional[GameState]:
        return None

    def render(self, surface: Any) -> None:
        surface.fill((25, 0, 0))
        font = pygame.font.SysFont(None, 32)
        lines = ["GAME OVER", f"Final score: {self.score}",
                 "Press ENTER to save your score"]
        for i, line in enumerate(lines):
            label = font.render(line, False, (255, 255, 255))
            surface.blit(label, (20, 60 + i * 36))
