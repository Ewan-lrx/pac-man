from typing import Any, Dict, List, Optional
import pygame
from ...game_loop.GameState import GameState
from ...game_score.GameScore import GameScore, score_path_from_config

_OPTIONS = ["Start Game", "Highscores", "Instructions", "Quit"]

_INSTRUCTIONS = [
    "INSTRUCTIONS:",
    "",
    "Arrows or WASD: move",
    "ESC: pause",
    "Eat every pacgum to win the level",
    "Avoid ghosts, unless they're blue!",
    "Press ENTER to go back",
    "",
    "CHEATS:",
    "F: toggle ghost freeze",
    "T: pause/unpause the timer",
    "L: +1 player life",
    "I: toggle invulnerability",
    "N: Skip the current level",
]


class MenuState(GameState):
    """Start a game, read the instructions, or quit."""

    def __init__(self, config: Dict[str, Any]) -> None:
        """Keep `config` around, ready to hand to PlayingState."""
        self.config = config
        self.selected = 0
        self.show_instructions = False
        self.show_highscores = False
        self.scores: List[Dict[str, Any]] = []

    def handle_key(self, key: str) -> Optional[GameState]:
        """
        Move the selection, open a sub-screen or start the game.

        UP/DOWN change the selected option and ENTER validates it. While
        the instructions or the highscores are shown, ENTER or ESCAPE
        goes back to the menu.

        Returns:
            A PlayingState when "Start Game" is chosen, None otherwise.
            Choosing "Quit" raises SystemExit.
        """
        if self.show_instructions or self.show_highscores:
            if key in ("ENTER", "ESCAPE"):
                self.show_instructions = False
                self.show_highscores = False
            return None

        if key == "UP":
            self.selected = (self.selected - 1) % len(_OPTIONS)
        elif key == "DOWN":
            self.selected = (self.selected + 1) % len(_OPTIONS)
        elif key == "ENTER":
            choice = _OPTIONS[self.selected]
            if choice == "Start Game":
                from .PlayingState import PlayingState
                return PlayingState(self.config)
            if choice == "Highscores":
                path = score_path_from_config(self.config)
                self.scores = GameScore(path).scores
                self.show_highscores = True
            elif choice == "Instructions":
                self.show_instructions = True
            elif choice == "Quit":
                raise SystemExit
        return None

    def update(self, dt: float) -> Optional[GameState]:
        """
        Nothing evolves over time in the menu.

        Returns:
            None: the menu only changes on a key press.
        """
        return None

    def render(self, surface: Any) -> None:
        """
        Draw the menu, the instructions or the highscores.
        """
        surface.fill((0, 0, 0))
        font = pygame.font.SysFont(None, 26)

        if self.show_instructions:
            for i, line in enumerate(_INSTRUCTIONS):
                label = font.render(line, False, (255, 255, 255))
                surface.blit(label, (20, 20 + i * 26))
            return

        if self.show_highscores:
            self._render_highscores(surface, font)
            return

        title_font = pygame.font.SysFont(None, 40)
        title = title_font.render("PAC-MAN", False, (255, 255, 0))
        surface.blit(title, (20, 20))

        for i, option in enumerate(_OPTIONS):
            color = (255, 255, 0) if i == self.selected else (200, 200, 200)
            label = font.render(option, False, color)
            surface.blit(label, (20, 80 + i * 32))

    def _render_highscores(self, surface: Any, font: Any) -> None:
        """
        Draw the top 10 as "1. Name - 1110 pts" (spec VI.8).
        """
        lines = ["HIGHSCORES:", ""]
        if self.scores:
            for rank, entry in enumerate(self.scores, start=1):
                lines.append(f"{rank}. {entry['name']} - {entry['score']} pts")
        else:
            lines.append("No scores yet, go set one!")
        lines += ["", "Press ENTER to go back"]
        for i, line in enumerate(lines):
            color = (255, 255, 0) if i == 0 else (255, 255, 255)
            label = font.render(line, False, color)
            surface.blit(label, (20, 20 + i * 26))
