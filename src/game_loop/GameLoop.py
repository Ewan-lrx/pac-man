"""GameLoop: pygame window, clock and event polling.

This is the only file that talks to pygame at the "mechanics" level
(window creation, Clock, event queue). Every key it reads is
translated into a plain string before being handed to the Engine,
which stays graphics-library-agnostic — mirrors MLX's own role
(mlx_new_window / mlx_key_hook / mlx_loop_hook), nothing more.
"""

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
    pygame.K_f: "F",  # cheat: toggle ghost freeze
}


class GameLoop:
    """Owns the pygame window and drives the Engine at a fixed frame rate."""

    def __init__(
        self, engine: Engine, width: int, height: int, fps: int = 60
    ) -> None:
        """Create the game window and get ready to run `engine`."""
        pygame.init()
        self.engine = engine
        self.surface = pygame.display.set_mode((width, height))
        pygame.display.set_caption("Pac-Man")
        self.clock = pygame.time.Clock()
        self.fps = fps

    def run(self) -> None:
        """Block until the window is closed, driving the Engine every frame."""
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
            self.engine.on_frame(dt, self.surface)
            pygame.display.flip()
        pygame.quit()
