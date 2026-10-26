from typing import Tuple
import pygame
from .Engine import Engine

_KEY_MAP = {
    pygame.K_UP: "UP",
    pygame.K_DOWN: "DOWN",
    pygame.K_LEFT: "LEFT",
    pygame.K_RIGHT: "RIGHT",
    pygame.K_w: "UP",
    pygame.K_s: "DOWN",
    pygame.K_a: "LEFT",
    pygame.K_d: "RIGHT",
    pygame.K_RETURN: "ENTER",
    pygame.K_ESCAPE: "ESCAPE",
    pygame.K_SPACE: "SPACE",
    pygame.K_f: "F",
    pygame.K_t: "T",
    pygame.K_l: "L",
    pygame.K_i: "I",
    pygame.K_n: "N",
    pygame.K_BACKSPACE: "BACKSPACE",
}

_SCREEN_SHARE_W = 0.95
_SCREEN_SHARE_H = 0.85
_MIN_WINDOW = 200


class GameLoop:
    def __init__(
        self, engine: Engine, width: int, height: int, fps: int = 60
    ) -> None:
        """
        Create the game window and get ready to run `engine`.
        """
        pygame.init()
        self.engine = engine
        width, height = self._fit_to_screen(width, height)
        self.surface = pygame.display.set_mode((width, height))
        pygame.display.set_caption("Pac-Man")
        self.clock = pygame.time.Clock()
        self.fps = fps

    @staticmethod
    def _fit_to_screen(width: int, height: int) -> Tuple[int, int]:
        """
        Shrink the requested window so it fits on the desktop, leaving
        room for the title bar and the task bar. Both sides shrink by
        the same factor, so the window keeps its shape and still hugs
        the maze. The screens adapt their drawing to the window they
        get, so a big maze on a small screen is drawn with smaller
        cells instead of being cut off.
        """
        info = pygame.display.Info()
        if info.current_w > 0 and info.current_h > 0:
            scale = min(1.0,
                        info.current_w * _SCREEN_SHARE_W / max(width, 1),
                        info.current_h * _SCREEN_SHARE_H / max(height, 1))
            width, height = int(width * scale), int(height * scale)
        return max(width, _MIN_WINDOW), max(height, _MIN_WINDOW)

    def run(self) -> None:
        """
        Block until the window is closed, driving the Engine every frame.
        """
        running = True
        while running:
            dt = self.clock.tick(self.fps) / 1000.0
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    key = _KEY_MAP.get(event.key)
                    if key is not None:
                        self.engine.on_key(key)
                    char = event.unicode
                    if char and char.isascii() and (char.isalnum()
                                                    or char == " "):
                        self.engine.on_text(char)
            self.engine.on_frame(dt, self.surface)
            pygame.display.flip()
        pygame.quit()
