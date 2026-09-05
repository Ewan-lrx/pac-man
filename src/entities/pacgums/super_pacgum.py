from typing import Tuple


class SuperPacgum:
    def __init__(self, pos: Tuple[int, int]) -> None:
        self.pos = pos
        self.has_been_eaten = False
