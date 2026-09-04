"""Ghost entity: autonomous movement through the maze."""

import random
from typing import Dict, List, Tuple

from ..player.Player import Player

# Wall bit codes, matching MazeGenerator's own encoding.
_WALL_N = 1
_WALL_E = 2
_WALL_S = 4
_WALL_W = 8

# direction -> (dx, dy, wall_bit_to_check)
_DIRECTIONS: Dict[str, Tuple[int, int, int]] = {
    "N": (0, -1, _WALL_N),
    "E": (1, 0, _WALL_E),
    "S": (0, 1, _WALL_S),
    "W": (-1, 0, _WALL_W),
}


class Ghost:
    """A ghost that chases, flees from, or wanders around the player."""

    def __init__(
        self,
        initial_pos: Tuple[int, int],
        player: Player,
        aggressive: bool,
        maze: List[List[int]],
    ) -> None:
        """Create a ghost at `initial_pos`.

        Args:
            initial_pos: (x, y) starting cell.
            player: the Player instance to chase or flee from.
            aggressive: if True, moves toward the player when not
                vulnerable; if False, moves randomly instead.
            maze: the raw maze grid (list[list[int]]) shared with the
                game manager — never the MazeGenerator object itself.
        """
        self.cur_pos = initial_pos
        self.player = player
        self.aggressive = aggressive
        self.maze = maze
        self.is_vulnerable = False

    def _possible_moves(self) -> Dict[str, Tuple[int, int]]:
        """Return {direction: (x, y)} for every neighbor reachable from
        the current cell (i.e. not blocked by a wall).
        """
        x, y = self.cur_pos
        cell = self.maze[y][x]
        height = len(self.maze)
        width = len(self.maze[0]) if height else 0
        moves: Dict[str, Tuple[int, int]] = {}
        for direction, (dx, dy, wall_bit) in _DIRECTIONS.items():
            if cell & wall_bit:
                continue  # wall in that direction, can't go there
            nx, ny = x + dx, y + dy
            if 0 <= nx < width and 0 <= ny < height:
                moves[direction] = (nx, ny)
        return moves

    def _distance_to_player(self, pos: Tuple[int, int]) -> float:
        """Euclidean distance from `pos` to the player's current cell."""
        px, py = self.player.cur_pos
        x, y = pos
        return ((x - px) ** 2 + (y - py) ** 2) ** 0.5

    def _runaway(self) -> Tuple[int, int]:
        """Move to the neighbor farthest from the player.

        Used while the ghost is vulnerable (e.g. after the player ate
        a super-pacgum).
        """
        moves = self._possible_moves()
        if not moves:
            return self.cur_pos
        self.cur_pos = max(moves.values(), key=self._distance_to_player)
        return self.cur_pos

    def _aggressive_move(self) -> Tuple[int, int]:
        """Move to the neighbor closest to the player."""
        moves = self._possible_moves()
        if not moves:
            return self.cur_pos
        self.cur_pos = min(moves.values(), key=self._distance_to_player)
        return self.cur_pos

    def _random_move(self) -> Tuple[int, int]:
        """Move to a random reachable neighbor."""
        moves = self._possible_moves()
        if not moves:
            return self.cur_pos
        self.cur_pos = random.choice(list(moves.values()))
        return self.cur_pos

    def move(self) -> Tuple[int, int]:
        """Advance the ghost by one cell according to its current state.

        Priority: flee if vulnerable, otherwise chase if aggressive,
        otherwise wander randomly.
        """
        if self.is_vulnerable:
            return self._runaway()
        if self.aggressive:
            return self._aggressive_move()
        return self._random_move()
