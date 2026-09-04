from typing import Tuple

from ...maze.Maze import Maze


class Player:
    def __init__(self, initial_pos: Tuple[int, int], lives: int = 3) -> None:
        """
        Create a player at `initial_pos` with `lives` starting lives.
        """
        self.cur_pos: Tuple[int, int] = initial_pos
        self.start_pos: Tuple[int, int] = initial_pos
        self.lives: int = lives
        self.can_eat: bool = False

    def move(self, direction: str, maze: Maze) -> bool:
        """
        Try to move one cell in direction
        Returns True if the move was possible (no wall in the way) and
        `cur_pos` was updated, False otherwise. Walking into a wall is
        simply ignored, like in the original game.
        """
        x, y = self.cur_pos
        if not maze.can_move(x, y, direction):
            return False
        self.cur_pos = maze.neighbors(x, y)[direction]
        return True

    def lose_life(self) -> bool:
        """
        Remove one life and respawn the player at the starting cell.
        Returns True if the player still has lives left, False if this
        was the last one (game over).
        """
        self.lives -= 1
        self.cur_pos = self.start_pos
        return self.lives > 0
