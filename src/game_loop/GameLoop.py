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
}

class GameLoop:
    def __init__(self, engine: Engine, width: int, height: int
                 fps: int = 60) -> None:
        """
        Create the game window and get ready to run the engine
        """
        pygame.init()
        self.engine = engine
        self.surface = pygame.display.set_mode((width, height))
        pygame.display.set_caption("PAC_MAN")
        self.clock = pygame.time.clock()
        self.fps = fps

    def run(self) -> None:
        """
        Block until the window is closed, driving the engine
        every frame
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
            self.engine.on_frame(dt, self.surface)
            pygame.display_flip()
        pygame.quit()
