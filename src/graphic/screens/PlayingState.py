from typing import Any, Dict, Optional
import pygame
from ...game_loop.GameState import GameState
from ...game_loop.LevelClock import LevelClock
from ...game_manager.GameManager import GameManager
from ...entities.pacgums.super_pacgum import SuperPacgum
from ...maze.Maze import WALL_E, WALL_N, WALL_S, WALL_W
from ...cheats.Cheats import Cheats

CELL_SIZE = 24
GHOST_TICK = 0.2
HUD_HEIGHT = 30

_KEY_TO_DIRECTION = {
    "UP": "N",
    "DOWN": "S",
    "LEFT": "W",
    "RIGHT": "E",
}


class PlayingState(GameState):
    def __init__(self, config: Dict[str, Any]) -> None:
        """
        Start a fresh game from `config` (the parsed config dict).
        """
        self.config = config
        self.gm = GameManager(config)
        self.level_clock = LevelClock(self.gm.level_max_time)
        self._ghost_accumulator = 0.0
        self.cheats = Cheats()

    def handle_key(self, key: str) -> Optional[GameState]:
        """
        Move the player, toggle a cheat, or open the pause menu on ESCAPE.
        """
        if key == "N":
            return self._advance_level()
        if key == "I":
            self.cheats.invu = not self.cheats.invu
        if key == "L":
            self.gm.player.lives += 1
        if key == "F":
            self.cheats.freeze = not self.cheats.freeze
            return None
        if key == "T":
            self.cheats.stop_time = not self.cheats.stop_time
            return None
        if key == "ESCAPE":
            from .PauseState import PauseState
            return PauseState(self)
        direction = _KEY_TO_DIRECTION.get(key)
        if direction is None:
            return None
        return self._state_for_status(self.gm.move_player(direction,
                                                          self.cheats.invu))

    def update(self, dt: float) -> Optional[GameState]:
        """
        Advance the level timer and move the ghosts on a fixed tick.
        """
        if not self.cheats.stop_time:
            self.level_clock.tick(dt)
        if self.level_clock.is_expired():
            from .GameOverState import GameOverState
            return GameOverState(self.gm.score, self.config)
        if self.cheats.freeze:
            self._ghost_accumulator = 0.0
            return None
        self._ghost_accumulator += dt
        while self._ghost_accumulator >= GHOST_TICK:
            self._ghost_accumulator -= GHOST_TICK
            status = self.gm.tick_ghosts(self.cheats.invu)
            next_state = self._state_for_status(status)
            if next_state is not None:
                return next_state
        return None

    def _state_for_status(self, status: Optional[str]) -> Optional[GameState]:
        """
        Translate a GameManager status string into a state transition.
        """
        if status == "game_over":
            from .GameOverState import GameOverState
            return GameOverState(self.gm.score, self.config)
        if status == "level_complete":
            self._advance_level()
        return None

    def _advance_level(self) -> Optional[GameState]:
        """
        Move on to the next level, or to VictoryState if that was the
        last one. Shared by the natural "all pacgums eaten" trigger and
        by the level-skip cheat, so both go through the exact same
        transition logic.
        """
        if self.gm.next_level():
            self.level_clock.reset()
            self.ghost_accumulator = 0.0
            return None
        from .VictoryState import VictoryState
        return VictoryState(self.gm.score, self.config)

    def render(self, surface: Any) -> None:
        """
        Draw the maze, gums, entities and HUD.
        """
        surface.fill((0, 0, 0))
        self._render_maze(surface)
        self._render_gums(surface)
        self._render_player(surface)
        self._render_ghosts(surface)
        self._render_hud(surface)

    def _render_maze(self, surface: Any) -> None:
        maze = self.gm.maze
        color = (60, 60, 220)
        for y in range(maze.height):
            for x in range(maze.width):
                cell = maze.grid[y][x]
                px, py = x * CELL_SIZE, y * CELL_SIZE + HUD_HEIGHT
                if cell & WALL_N:
                    pygame.draw.line(surface, color,
                                     (px, py), (px + CELL_SIZE, py), 2)
                if cell & WALL_S:
                    pygame.draw.line(
                        surface, color,
                        (px, py + CELL_SIZE),
                        (px + CELL_SIZE, py + CELL_SIZE), 2,
                    )
                if cell & WALL_W:
                    pygame.draw.line(surface, color,
                                     (px, py), (px, py + CELL_SIZE), 2)
                if cell & WALL_E:
                    pygame.draw.line(
                        surface, color,
                        (px + CELL_SIZE, py),
                        (px + CELL_SIZE, py + CELL_SIZE), 2,
                    )

    def _render_gums(self, surface: Any) -> None:
        for row in self.gm.pacgums:
            for gum in row:
                if gum is None:
                    continue
                gx, gy = gum.pos
                cx = gx * CELL_SIZE + CELL_SIZE // 2
                cy = gy * CELL_SIZE + CELL_SIZE // 2 + HUD_HEIGHT
                radius = 5 if isinstance(gum, SuperPacgum) else 2
                pygame.draw.circle(surface, (255, 255, 255), (cx, cy), radius)

    def _render_player(self, surface: Any) -> None:
        x, y = self.gm.player.cur_pos
        cx = x * CELL_SIZE + CELL_SIZE // 2
        cy = y * CELL_SIZE + CELL_SIZE // 2 + HUD_HEIGHT
        pygame.draw.circle(surface, (255, 255, 0),
                           (cx, cy), CELL_SIZE // 2 - 2)

    def _render_ghosts(self, surface: Any) -> None:
        for ghost in self.gm.ghosts:
            x, y = ghost.cur_pos
            cx = x * CELL_SIZE + CELL_SIZE // 2
            cy = y * CELL_SIZE + CELL_SIZE // 2 + HUD_HEIGHT
            color = (100, 100, 255) if ghost.is_vulnerable else (255, 0, 0)
            pygame.draw.circle(surface, color, (cx, cy), CELL_SIZE // 2 - 2)

    def _render_hud(self, surface: Any) -> None:
        font = pygame.font.SysFont(None, 22)
        text = (
            f"Score: {self.gm.score}   "
            f"Lives: {self.gm.player.lives}   "
            f"Time: {int(self.level_clock.remaining)}   "
            f"Current Level: {self.gm.current_level}"
        )
        if self.cheats.freeze:
            text += "   [FREEZE]"
        if self.cheats.invu:
            text += "   [INVULNERABLE]"
        if self.cheats.stop_time:
            text += "   [TIME PAUSED]"
        label = font.render(text, False, (255, 255, 255))
        surface.blit(label, (5, 5))
