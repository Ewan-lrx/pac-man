from typing import Any, Dict, Optional
import pygame
from ...game_loop.GameState import GameState
from ...game_loop.LevelClock import LevelClock
from ...game_manager.GameManager import GameManager
from ...entities.pacgums.super_pacgum import SuperPacgum
from ...maze.Maze import WALL_E, WALL_N, WALL_S, WALL_W
from ...cheats.Cheats import Cheats

CELL_SIZE = 24
MIN_CELL_SIZE = 4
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
        self.gm.update_timers(dt)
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
            return self._advance_level()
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
            self._ghost_accumulator = 0.0
            return None
        from .VictoryState import VictoryState
        return VictoryState(self.gm.score, self.config)

    def render(self, surface: Any) -> None:
        """
        Draw the maze, gums, entities and HUD.
        """
        surface.fill((0, 0, 0))
        cell = self._cell_size(surface)
        self._render_maze(surface, cell)
        self._render_gums(surface, cell)
        self._render_player(surface, cell)
        self._render_ghosts(surface, cell)
        self._render_hud(surface)

    def _cell_size(self, surface: Any) -> int:
        """
        Size in pixels of one maze cell: CELL_SIZE when the window is
        big enough, smaller when it is not (the window never exceeds the
        screen), so a big maze always fits entirely on screen.
        """
        width: int
        height: int
        width, height = surface.get_size()
        maze = self.gm.maze
        fit = min(width // maze.width, (height - HUD_HEIGHT) // maze.height)
        return max(MIN_CELL_SIZE, min(CELL_SIZE, fit))

    def _render_maze(self, surface: Any, cell_size: int) -> None:
        """
        Draw the walls of every cell of the maze.

        Args:
            surface: the surface to draw on.
            cell_size: size in pixels of one maze cell.
        """
        maze = self.gm.maze
        color = (60, 60, 220)
        thickness = max(1, cell_size // 12)
        for y in range(maze.height):
            for x in range(maze.width):
                cell = maze.grid[y][x]
                px, py = x * cell_size, y * cell_size + HUD_HEIGHT
                if cell & WALL_N:
                    pygame.draw.line(surface, color,
                                     (px, py), (px + cell_size, py),
                                     thickness)
                if cell & WALL_S:
                    pygame.draw.line(
                        surface, color,
                        (px, py + cell_size),
                        (px + cell_size, py + cell_size), thickness,
                    )
                if cell & WALL_W:
                    pygame.draw.line(surface, color,
                                     (px, py), (px, py + cell_size),
                                     thickness)
                if cell & WALL_E:
                    pygame.draw.line(
                        surface, color,
                        (px + cell_size, py),
                        (px + cell_size, py + cell_size), thickness,
                    )

    def _render_gums(self, surface: Any, cell_size: int) -> None:
        """
        Draw the remaining pacgums, super-pacgums being bigger.

        Args:
            surface: the surface to draw on.
            cell_size: size in pixels of one maze cell.
        """
        small = max(1, cell_size // 12)
        big = max(2, cell_size * 5 // 24)
        for row in self.gm.pacgums:
            for gum in row:
                if gum is None:
                    continue
                gx, gy = gum.pos
                cx = gx * cell_size + cell_size // 2
                cy = gy * cell_size + cell_size // 2 + HUD_HEIGHT
                radius = big if isinstance(gum, SuperPacgum) else small
                pygame.draw.circle(surface, (255, 255, 255), (cx, cy), radius)

    @staticmethod
    def _character_radius(cell_size: int) -> int:
        """
        Radius of the player and of the ghosts for a given cell size.
        """
        return max(2, cell_size // 2 - max(1, cell_size // 12))

    def _render_player(self, surface: Any, cell_size: int) -> None:
        """
        Draw the player on its current cell.

        Args:
            surface: the surface to draw on.
            cell_size: size in pixels of one maze cell.
        """
        x, y = self.gm.player.cur_pos
        cx = x * cell_size + cell_size // 2
        cy = y * cell_size + cell_size // 2 + HUD_HEIGHT
        pygame.draw.circle(surface, (255, 255, 0), (cx, cy),
                           self._character_radius(cell_size))

    def _render_ghosts(self, surface: Any, cell_size: int) -> None:
        """
        Draw every ghost that is on the board, blue when edible.

        Eaten ghosts are skipped until they respawn.

        Args:
            surface: the surface to draw on.
            cell_size: size in pixels of one maze cell.
        """
        for ghost in self.gm.ghosts:
            if ghost.is_eaten:
                continue
            x, y = ghost.cur_pos
            cx = x * cell_size + cell_size // 2
            cy = y * cell_size + cell_size // 2 + HUD_HEIGHT
            color = (100, 100, 255) if ghost.is_vulnerable else (255, 0, 0)
            pygame.draw.circle(surface, color, (cx, cy),
                               self._character_radius(cell_size))

    def _render_hud(self, surface: Any) -> None:
        """
        Draw the top line: score, lives, remaining time and level,
        followed by the tags of the active cheats.

        Args:
            surface: the surface to draw on.
        """
        font = pygame.font.SysFont(None, 22)
        text = (
            f"Score: {self.gm.score}   "
            f"Lives: {self.gm.player.lives}   "
            f"Time: {int(self.level_clock.remaining)}   "
            f"Current Level: {self.gm.current_level + 1}"
        )
        if self.cheats.freeze:
            text += "   [FREEZE]"
        if self.cheats.invu:
            text += "   [INVULNERABLE]"
        if self.cheats.stop_time:
            text += "   [TIME PAUSED]"
        label = font.render(text, False, (255, 255, 255))
        surface.blit(label, (5, 5))
