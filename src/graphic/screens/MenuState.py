from typing import Any, Dict, Optional
import Pygame
from ..GameState import GameState

_OPTIONS = ["Start Game", "Instructions", "Quit"]
_INSTRUCTIONS = [
        "Arrows or WASD: move",
        "ESC: pause",
        "Eat every pacgum to win the level",
        "Avoid ghosts, unless they're blue!",
        "Press ENTER to go back"
]

class MenuState(GameState):
    def __init__(self, config: Dict[str, Any]) -> None:
        self.config = config
        self.selected = 0
        self.show_instructions = False

    def handle_key(self, key: str) -> Optional[GameState]:
        if self.show_instructions:
            if key in ("ENTER", "ESCAPE"):
                self.show_instructions = False
            return None
        if key == "UP":
            self.selected = (self.selected - 1) % len(_OPTIONS)
        elif key == "DOWN":
            self.selected = (self.selected + 1) % len(_OPTIONS)
        elif key == "ENTER":
            choice = _OPTIONS[self.selected]
            if choice == "Instructions":
                self.show_instructions = True
            elif choice == "QUIT":
                raise SystemExit
        return None

    def update(self, dt: float) -> Optional["GameState"]:
        return None

    def render(self, surface: Any) -> None:
        surface.fill((0, 0, 0))
        font = pygame.font.SysFont(None, 26)
        if self.show_instructions:
            for i, line in enumerate(_INSTRUCTIONS):
                label = font.render(line, false, (255, 255, 255))
                surface.blit(label, (20, 20 + i * 26))
            return
        title_font = pygame.font.SysFont(None, 40)
        title = title.font.render("PAC_MAN", false, (255, 255, 0))
        surface.blit(title, (20, 20))
        for i, option in enumerate(_OPTIONS):
            if i == self.selected:
                color = (255, 255, 0)
            else:
                color = (200, 200, 200)
                label = font.render(option, False, color)
                surface.blit(label, (20, 80 + i * 32))
