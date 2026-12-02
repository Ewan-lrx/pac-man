from typing import Tuple


class Pacgum:
    def __init__(self, pos: Tuple[int, int]) -> None:
        """
       Create a regular pacgum.
        Args:
        pos: (x, y) cell of the maze where the pacgum sits.
        """
        self.pos = pos
        self.has_been_eaten = False
