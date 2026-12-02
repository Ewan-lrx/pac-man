from typing import Any, Dict, Optional
import pygame
from ...game_loop.GameState import GameState


class VictoryState(GameState):
    def __init__(self, score: int, config: Dict[str, Any]) -> None:
        """
        Remember the run's `score` and the original `config`.
        """
        self.score = score
        self.config = config

    def handle_key(self, key: str) -> Optional[GameState]:
        """
        Go to the name entry screen when ENTER is pressed.

        Returns:
            The EnterNameState on ENTER, None for any other key.
        """
        if key == "ENTER":
            from .EnterNameState import EnterNameState
            return EnterNameState(self.score, self.config, "YOU WIN!")
        return None

    def update(self, dt: float) -> Optional[GameState]:
        """
        Nothing evolves over time on this screen.

        Returns:
            None: the screen only changes on a key press.
        """
        return None

    def render(self, surface: Any) -> None:
        """
        Draw the victory message and the final score.
        """
        surface.fill((0, 25, 0))
        font = pygame.font.SysFont(None, 32)
        lines = ["YOU WIN!", f"Final score: {self.score}",
                 "Press ENTER to save your score"]
        for i, line in enumerate(lines):
            label = font.render(line, False, (255, 255, 255))
            surface.blit(label, (20, 60 + i * 36))
