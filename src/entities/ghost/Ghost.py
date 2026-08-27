from typing import Any, Tuple

class Ghost:
    def __init__(self, initial_pos: Any,
                 player: Any, agressive_behavior: bool,
                 cur_pos_value: int) -> None:
        self.cur_pos = initial_pos
        self.cur_pos_value = cur_pos_value
        self.is_vulnerable = False
        self.player = player
        self.agressive_behavior = agressive_behavior

    def calc_player_dist(self, x: int, y: int) -> float:
        return ((x - self.player.cur_pos[0]) ** 2 +
                (y - self.player.cur_pos[1] ** 2) ** 0.5

    def get_possible_movement(self) -> list[str]:


    def runaway(self) -> Tuple[int, int]:

