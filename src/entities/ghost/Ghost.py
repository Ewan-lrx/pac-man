from typing import Any, Tuple, Dict
from random import shuflle
import MazeGenerator

class Ghost:
    def __init__(self, initial_pos: Any,
                 player: Any, agressive_behavior: bool,
                 maze: Any) -> None:
        self.cur_pos = initial_pos
        self.cur_pos_value = cur_pos_value
        self.is_vulnerable = False
        self.player = player
        self.agressive_behavior = agressive_behavior
        self.maze = maze

    def calc_player_dist(self, x: int, y: int) -> float:
    """
    Calculates the heuristic distance between 2 points
    """
        return ((x - self.player.cur_pos[0]) ** 2 +
                (y - self.player.cur_pos[1] ** 2) ** 0.5

    def get_possible_mov(self) -> Dict[str, int]:
        return {'N': pos & 1,
                'E': pos & 2,
                'S': pos & 4,
                'W': pos & 8}


    def runaway(self) -> Tuple[int, int]:
    """
    Behavior of the ghosts when the player can it them.
    Custom implementation of A*: calculates the distance from the player
    on every possible adjacent cell and moves to the farthest cell from
    the player
    """
        try:
            cost = []
            possible_moves = self.get_possible_mov(self.cur_pos)
            if possible_moves['N']:
                cost.append(self.calc_player_dist(self.maze._maze[cur_pos[0] + 1][cur_pos[1]]))
            else
                cost.append(10000000000)
            if possible_moves['E']:
                cost.append(self.calc_player_dist(self.maze._maze[cur_pos[0]][cur_pos[1] + 1]))
            else
                cost.append(10000000000)
            if possible_moves['S']:
                cost.append(self.calc_player_dist(self.maze._maze[cur_pos[0] - 1][cur_pos[1]]))
            else
                cost.append(10000000000)
            if possible_moves['W']:
                cost.append(self.calc_player_dist(self.maze._maze[cur_pos[0]][cur_pos[1] - 1]))
            else
                cost.append(10000000000)
            if max(cost) == cost[0]:
                self.cur_pos = tuple(cur_pos[0] + 1, cur_pos[1])
            if max(cost) == cost[1]:
                self.cur_pos = tuple(cur_pos[0], cur_pos[1] + 1)
            if max(cost) == cost[2]:
                self.cur_pos = tuple(cur_pos[0] - 1, cur_pos[1] - 1)
            if max(cost) == cost[3]:
                self.cur_pos  = tuple(cur_pos[0], cur_pos[1] - 1)
            return self.cur_pos
        except Exception as e:
            print(f"ERROR: {e}")
            exit()

    def agressive_move(self) -> Tuple[int, int]:
    """
    Second behavior of a ghost (bottom right ghost).
    Custom implementation of A*: calculates the distance from the player
    on every possible adjacent cell and moves to the closest cell from
    the player
    """

        try:
            cost = []
            possible_moves = self.get_possible_mov(self.cur_pos)
            if possible_moves['N']:
                cost.append(self.calc_player_dist(self.maze._maze[cur_pos[0] + 1][cur_pos[1]]))
            else
                cost.append(10000000000)
            if possible_moves['E']:
                cost.append(self.calc_player_dist(self.maze._maze[cur_pos[0]][cur_pos[1] + 1]))
            else
                cost.append(10000000000)
            if possible_moves['S']:
                cost.append(self.calc_player_dist(self.maze._maze[cur_pos[0] - 1][cur_pos[1]]))
            else
                cost.append(10000000000)
            if possible_moves['W']:
                cost.append(self.calc_player_dist(self.maze._maze[cur_pos[0]][cur_pos[1] - 1]))
            else
                cost.append(10000000000)
            if min(cost) == cost[0]:
                self.cur_pos = tuple(cur_pos[0] + 1, cur_pos[1])
            if min(cost) == cost[1]:
                self.cur_pos = tuple(cur_pos[0], cur_pos[1] + 1)
            if min(cost) == cost[2]:
                self.cur_pos = tuple(cur_pos[0] - 1, cur_pos[1] - 1)
            if min(cost) == cost[3]:
                self.cur_pos  = tuple(cur_pos[0], cur_pos[1] - 1)
            return self.cur_pos
        except Exception as e:
            print(f"ERROR: {e}")
            exit()

    def random_move(self) -> Tuple[int, int]:
    """
    Moves randomly to an adjacent cell
    """
        try:
            possible_moves = self.get_possible_mov(self.cur_pos)
            moves = ['N', 'E', 'S', 'W']
            random.shuffle(moves)
            for c in moves:
                if possible_moves[c] != 10000000000:
                    move = c
                    break
            if c == 'N':
                self.cur_pos = tuple(cur_pos[0] + 1, cur_pos[1])
            elif c == 'E':
                self.cur_pos = tuple(cur_pos[0], cur_pos[1] + 1)
            elif c == 'S':
                self.cur_pos = tuple(cur_pos[0] - 1, cur_pos[1] - 1)
            elif c == 'W':
                self.cur_pos  = tuple(cur_pos[0], cur_pos[1] - 1)
            else
                raise ValueError("Isolated cell: movement impossible"
            return self.cur_pos
        except Exception as e:
            print(f"ERROR: {e}")
            exit()
