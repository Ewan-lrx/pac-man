from typing import Any

class Player:
    def __init__(self, initial_pos: Any) -> None:
        self.cur_pos = initial_pos
        self.can_eat = False

