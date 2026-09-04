from typing import Dict, List, Tuple

WALL_N = 1
WALL_E = 2
WALL_S = 4
WALL_W = 8
BLOCKED_CELL = 15

_DIRECTIONS: Dict[str, Tuple[int, int, int]] = {
    "N": (0, -1, WALL_N),
    "E": (1, 0, WALL_E),
    "S": (0, 1, WALL_S),
    "W": (-1, 0, WALL_W),
}


class Maze:
    """
    Read-only view over a maze grid (list[list[int]]).
    """

    def __init__(self, grid: List[List[int]]) -> None:
        """
        Wrap `grid`, as produced by MazeGenerator's `.maze` property."""
        self.grid = grid
        self.height = len(grid)
        self.width = len(grid[0]) if grid else 0

    def in_bounds(self, x: int, y: int) -> bool:
        """
        Return True if (x, y) is inside the maze.
        """
        return 0 <= x < self.width and 0 <= y < self.height

    def is_blocked_cell(self, x: int, y: int) -> bool:
        """
        Return True if (x, y) is part of the '42' decorative pattern
        (fully walled on all 4 sides, never walkable).
        """
        return self.grid[y][x] == BLOCKED_CELL

    def can_move(self, x: int, y: int, direction: str) -> bool:
        """
        Return True if there is no wall between (x, y) and its
        direction neighbor, and that neighbor is inside the maze.
        """
        if direction not in _DIRECTIONS:
            raise ValueError(f"Unknown direction: {direction}")
        dx, dy, wall_bit = _DIRECTIONS[direction]
        if self.grid[y][x] & wall_bit:
            return False
        return self.in_bounds(x + dx, y + dy)

    def neighbors(self, x: int, y: int) -> Dict[str, Tuple[int, int]]:
        """
        Return {direction: (x, y)} for every reachable neighbor cell.
        """
        result: Dict[str, Tuple[int, int]] = {}
        for direction, (dx, dy, _) in _DIRECTIONS.items():
            if self.can_move(x, y, direction):
                result[direction] = (x + dx, y + dy)
        return result

    def find_open_cell_near(self, cx: int, cy: int) -> Tuple[int, int]:
        """
        Return the closest walkable cell to (cx, cy), spiralling outward.
        Needed because the maze center (where the player spawns) overlaps
        the decorative '42' pattern, whose cells are sealed off.
        """
        if not self.is_blocked_cell(cx, cy):
            return (cx, cy)
        max_radius = max(self.width, self.height)
        for radius in range(1, max_radius + 1):
            for dx in range(-radius, radius + 1):
                for dy in range(-radius, radius + 1):
                    x, y = cx + dx, cy + dy
                    if self.in_bounds(x, y) and not self.is_blocked_cell(x, y):
                        return (x, y)
        return (cx, cy)
