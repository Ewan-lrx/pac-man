from typing import Tuple


class SuperPacgum:
    def __init__(self, pos: Tuple[int, int]) -> None:
        """
        Create a super-pacgum (power pellet).
        Args:
        pos: (x, y) cell of the maze where the super-pacgum sits.
        """
        self.pos = pos
        self.has_been_eaten = False
