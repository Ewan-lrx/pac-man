import math
import random
from typing import Tuple

from ..player.Player import Player
from ...maze.Maze import Maze


class Ghost:
    def __init__(
        self,
        initial_pos: Tuple[int, int],
        player: Player,
        aggressive: bool,
        maze: Maze,
    ) -> None:
        """
        Create a ghost at `initial_pos`.
        Args:
            initial_pos: (x, y) starting cell — also its "home" corner,
                where it respawns after being eaten.
            player: the Player instance to chase or flee from.
            aggressive: if True, moves toward the player when not
                vulnerable; if False, moves randomly instead.
            maze: the shared Maze wrapper used to resolve legal moves.
        """
        self.cur_pos = initial_pos
        self.start_pos = initial_pos
        self.player = player
        self.aggressive = aggressive
        self.maze = maze
        self.is_vulnerable = False

    def _distance_to_player(self, pos: Tuple[int, int]) -> float:
        """
        Euclidean distance from `pos` to the player's current cell.
        """
        px, py = self.player.cur_pos
        x, y = pos
        return math.hypot(x - px, y - py)

    def _runaway(self) -> Tuple[int, int]:
        """
        Move to the neighbor farthest from the player.
        Used while the ghost is vulnerable (e.g. after the player ate
        a super-pacgum).
        """
        moves = self.maze.neighbors(*self.cur_pos)
        if not moves:
            return self.cur_pos
        self.cur_pos = max(moves.values(), key=self._distance_to_player)
        return self.cur_pos

    def _aggressive_move(self) -> Tuple[int, int]:
        """
        Move to the neighbor closest to the player.
        """
        moves = self.maze.neighbors(*self.cur_pos)
        if not moves:
            return self.cur_pos
        self.cur_pos = min(moves.values(), key=self._distance_to_player)
        return self.cur_pos

    def _random_move(self) -> Tuple[int, int]:
        """
        Move to a random reachable neighbor.
        """
        moves = self.maze.neighbors(*self.cur_pos)
        if not moves:
            return self.cur_pos
        self.cur_pos = random.choice(list(moves.values()))
        return self.cur_pos

    def move(self) -> Tuple[int, int]:
        """
        Advance the ghost by one cell according to its current state.
        Priority: flee if vulnerable, otherwise chase if aggressive,
        otherwise wander randomly.
        """
        if self.is_vulnerable:
            return self._runaway()
        if self.aggressive:
            return self._aggressive_move()
        return self._random_move()
