from typing import Any, Dict, Optional
import pygame
from ...game_loop.GameState import GameState
from ...game_score.GameScore import (
    MAX_NAME_LENGTH, GameScore, score_path_from_config
)


class EnterNameState(GameState):
    def __init__(self, score: int, config: Dict[str, Any],
                 title: str) -> None:
        """
        Ask the player for a name, then record `score` in the highscores
        (spec V.5: "Allow players to enter their name when they end the
        game (win or lose)"). Shared by GameOverState and VictoryState.
        `title` is the header line of the screen that led here
        ("GAME OVER" or "YOU WIN!").
        """
        self.score = score
        self.config = config
        self.title = title
        self.name = ""

    def handle_key(self, key: str) -> Optional[GameState]:
        """
        BACKSPACE erases the last character, ENTER saves and leaves.
        Letters arrive through `handle_text`, not here.
        """
        if key == "BACKSPACE":
            self.name = self.name[:-1]
        elif key == "ENTER":
            return self._save_and_leave()
        return None

    def handle_text(self, char: str) -> Optional[GameState]:
        """
        Append a typed character, up to MAX_NAME_LENGTH. GameScore does
        the final sanitizing (alphanumeric + spaces) when saving.
        """
        if len(self.name) < MAX_NAME_LENGTH:
            self.name += char
        return None

    def _save_and_leave(self) -> GameState:
        """
        Record the score and go back to the main menu. The file is
        re-read right before saving, so the new entry is merged with
        whatever is on disk at that moment. A save failure is reported
        by GameScore itself and never crashes the game.
        """
        scores = GameScore(score_path_from_config(self.config))
        scores.add_score(self.name, self.score)
        scores.save_score()
        from .MenuState import MenuState
        return MenuState(self.config)

    def update(self, dt: float) -> Optional[GameState]:
        """
        Nothing evolves over time on this screen.

        Returns:
            None: the screen only changes on a key press.
        """
        return None

    def render(self, surface: Any) -> None:
        """
        Draw the title, the final score and the name being typed.
        """
        surface.fill((10, 10, 10))
        font = pygame.font.SysFont(None, 32)
        lines = [
            (self.title, (255, 255, 0)),
            (f"Final score: {self.score}", (255, 255, 255)),
            ("", (255, 255, 255)),
            (f"Enter your name (max {MAX_NAME_LENGTH}):", (255, 255, 255)),
            (f"> {self.name}_", (0, 255, 0)),
            ("", (255, 255, 255)),
            ("ENTER: save    BACKSPACE: erase", (150, 150, 150)),
        ]
        for i, (line, color) in enumerate(lines):
            label = font.render(line, False, color)
            surface.blit(label, (20, 60 + i * 36))
