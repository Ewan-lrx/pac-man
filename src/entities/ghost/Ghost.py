import math
import random
from typing import AbstractSet, Dict, FrozenSet, Tuple
from ..player.Player import Player
from ...maze.Maze import Maze

_NO_BLOCKED: FrozenSet[Tuple[int, int]] = frozenset()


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
        self.is_eaten = False
        self.respawn_remaining = 0.0

    def eat(self, delay: float) -> None:
        """
        Take the ghost off the board for `delay` seconds (spec VI.3:
        "respawn to their corner after a while when eaten"). While
        eaten it isn't drawn, doesn't move and can't touch the player.
        """
        self.is_eaten = True
        self.is_vulnerable = False
        self.respawn_remaining = delay
        self.cur_pos = self.start_pos

    def respawn(self) -> None:
        """
        Put the ghost back on the board, at its corner, as a normal
        (non-edible) ghost.
        """
        self.is_eaten = False
        self.is_vulnerable = False
        self.respawn_remaining = 0.0
        self.cur_pos = self.start_pos

    def _distance_to_player(self, pos: Tuple[int, int]) -> float:
        """
        Euclidean distance from `pos` to the player's current cell.
        """
        px, py = self.player.cur_pos
        x, y = pos
        return math.hypot(x - px, y - py)

    def _candidate_moves(
        self, blocked: AbstractSet[Tuple[int, int]]
    ) -> Dict[str, Tuple[int, int]]:
        """
        Reachable neighbor cells, excluding ones another ghost occupies.
        If every exit is taken (e.g. a dead end whose only way out has
        just been entered by another ghost), the list is empty and the
        ghost simply waits one tick where it is: waiting is harmless,
        whereas landing on another ghost glues the two together (same
        position + same player = same deterministic moves, forever).
        """
        moves = self.maze.neighbors(*self.cur_pos)
        return {d: pos for d, pos in moves.items() if pos not in blocked}

    def _runaway(self, blocked: AbstractSet[Tuple[int, int]]
                 ) -> Tuple[int, int]:
        """
        Move to the neighbor farthest from the player.
        Used while the ghost is vulnerable (e.g. after the player ate
        a super-pacgum).
        """
        moves = self._candidate_moves(blocked)
        if not moves:
            return self.cur_pos
        self.cur_pos = max(moves.values(), key=self._distance_to_player)
        return self.cur_pos

    def _aggressive_move(self, blocked: AbstractSet[Tuple[int, int]]
                         ) -> Tuple[int, int]:
        """
        Move to the neighbor closest to the player.
        """
        moves = self._candidate_moves(blocked)
        if not moves:
            return self.cur_pos
        self.cur_pos = min(moves.values(), key=self._distance_to_player)
        return self.cur_pos

    def _random_move(self, blocked: AbstractSet[Tuple[int, int]]
                     ) -> Tuple[int, int]:
        """
        Move to a random reachable neighbor.
        """
        moves = self._candidate_moves(blocked)
        if not moves:
            return self.cur_pos
        self.cur_pos = random.choice(list(moves.values()))
        return self.cur_pos

    def move(self, blocked: AbstractSet[Tuple[int, int]] = _NO_BLOCKED
             ) -> Tuple[int, int]:
        """
        Advance the ghost by one cell according to its current state.
        Args:
            blocked: cells currently occupied by other ghosts, to avoid
                landing on top of them (see `_candidate_moves`).

        Priority: flee if vulnerable, otherwise chase if aggressive,
        otherwise wander randomly. An eaten ghost stays where it is.
        """
        if self.is_eaten:
            return self.cur_pos
        if self.is_vulnerable:
            return self._runaway(blocked)
        if self.aggressive:
            return self._aggressive_move(blocked)
        return self._random_move(blocked)
