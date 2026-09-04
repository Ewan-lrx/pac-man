"""Game manager: orchestrates maze generation, entities and game state."""

from typing import Any, Callable, Dict, List, Optional, Tuple

from mazegenerator import MazeGenerator

from ..entities.player.Player import Player
from ..entities.ghost.Ghost import Ghost
from ..entities.pacgums.pacgum import Pacgum
from ..entities.pacgums.super_pacgum import SuperPacgum

# Wall bit codes, matching MazeGenerator's own encoding.
_WALL_N = 1
_WALL_E = 2
_WALL_S = 4
_WALL_W = 8
_BLOCKED_CELL = 15  # "42" pattern cell: closed on all 4 sides, never walkable.


class GameManager:
    """Owns the current level's maze, entities and score."""

    def __init__(self, config: Dict[str, Any]) -> None:
        """Build the game state from a parsed config dict.

        Every value is validated and clamped to a safe default instead
        of raising, so a malformed config never crashes the program
        (spec V.3: "clamp to safe defaults, log a clear message, and
        continue").
        """
        self.highscore_file: str = config.get("highscore_filename", "highscore")
        self.lives: int = config.get("lives", 3)
        self.levels: List[Dict[str, int]] = config.get(
            "level", [{"width": 20, "height": 20}]
        )
        self.pacgum_points: int = config.get("points_per_pacgum", 10)
        self.super_pacgum_points: int = config.get("points_per_super_pacgum", 50)
        self.ghost_points: int = config.get("points_per_ghost", 200)
        self.seed: int = config.get("seed", 42)
        self.level_max_time: int = config.get("level_max_time", 90)
        self._validate_data()
        # TODO: validate each entry of self.levels individually
        # (missing/negative/non-int width or height) — see to_do.txt.

        self.current_level: int = 0
        self.score: int = 0
        self.width: int = 0
        self.height: int = 0
        self.maze: List[List[int]] = []
        self.pacgums: List[List[Optional[object]]] = []
        self.ghosts: List[Ghost] = []
        self.player: Optional[Player] = None

        self._load_level(self.current_level)

    # ------------------------------------------------------------------
    # Level loading
    # ------------------------------------------------------------------

    def _load_level(self, index: int) -> None:
        """Generate the maze for level `index` and (re)populate entities.

        Levels after the first always use a fresh random seed (seed=0),
        so the maze is only ever generated when the player actually
        reaches that level, matching the "each subsequent level is a
        maze randomly generated" requirement (spec VI.1).
        """
        try:
            level = self.levels[index]
            self.width = int(level["width"])
            self.height = int(level["height"])
            level_seed = self.seed if index == 0 else 0
            maze_gen = MazeGenerator(
                size=(self.width, self.height),
                perfect=False,
                seed=level_seed,
            )
            self.maze = maze_gen.maze  # public property, never touch ._maze

            spawn = self._find_open_cell_near(self.width // 2, self.height // 2)
            self.player = Player(spawn)

            self.ghosts = self._create_ghosts()
            self.pacgums = self._create_gums()
        except Exception as exc:
            print(f"ERROR: unable to load level {index}: {exc}")
            raise

    # ------------------------------------------------------------------
    # Validation
    # ------------------------------------------------------------------

    def _validate_data(self) -> None:
        """Clamp every config value to a safe default when invalid."""
        self.highscore_file = self._safe_str(
            self.highscore_file, "highscore", lambda v: bool(v)
        )
        self.lives = self._safe_int(self.lives, 3, lambda v: v > 0)
        if not self.levels:
            print("Invalid levels, switching to default: width 20, height 20")
            self.levels = [{"width": 20, "height": 20}]
        self.pacgum_points = self._safe_int(self.pacgum_points, 10, lambda v: v > 0)
        self.super_pacgum_points = self._safe_int(
            self.super_pacgum_points, 50, lambda v: v > 0
        )
        self.ghost_points = self._safe_int(self.ghost_points, 200, lambda v: v > 0)
        self.seed = self._safe_int(self.seed, 42, lambda v: v >= 0)
        self.level_max_time = self._safe_int(
            self.level_max_time, 90, lambda v: v > 0
        )

    @staticmethod
    def _safe_int(value: Any, default: int, is_valid: Callable[[int], bool]) -> int:
        """Cast `value` to int and check it with `is_valid`, else fall back.

        Catches both bad types (e.g. a string that isn't a number) and
        bad values (e.g. a negative number) in one place.
        """
        try:
            casted = int(value)
            if not is_valid(casted):
                raise ValueError(f"{value} fails validation")
            return casted
        except (TypeError, ValueError) as exc:
            print(f"Invalid value {value!r} ({exc}), using default: {default}")
            return default

    @staticmethod
    def _safe_str(value: Any, default: str, is_valid: Callable[[Any], bool]) -> str:
        """Same idea as `_safe_int`, for plain values like filenames."""
        try:
            if not is_valid(value):
                raise ValueError(f"{value} fails validation")
            return str(value)
        except (TypeError, ValueError) as exc:
            print(f"Invalid value {value!r} ({exc}), using default: {default}")
            return default

    # ------------------------------------------------------------------
    # Spawn helpers
    # ------------------------------------------------------------------

    def _find_open_cell_near(self, cx: int, cy: int) -> Tuple[int, int]:
        """Return the closest walkable cell to (cx, cy), spiralling outward.

        Needed because the maze center (where the player spawns) overlaps
        the decorative '42' pattern, whose cells (value 15) are sealed off.
        """
        if self.maze[cy][cx] != _BLOCKED_CELL:
            return (cx, cy)
        max_radius = max(self.width, self.height)
        for radius in range(1, max_radius + 1):
            for dx in range(-radius, radius + 1):
                for dy in range(-radius, radius + 1):
                    x, y = cx + dx, cy + dy
                    if (
                        0 <= x < self.width
                        and 0 <= y < self.height
                        and self.maze[y][x] != _BLOCKED_CELL
                    ):
                        return (x, y)
        return (cx, cy)  # should never happen on a real generated maze

    # ------------------------------------------------------------------
    # Entities creation
    # ------------------------------------------------------------------

    def _create_ghosts(self) -> List[Ghost]:
        """Create the 4 ghosts, one per corner.

        Top-left, top-right and bottom-left get a randomly-moving ghost;
        bottom-right gets an aggressive (player-seeking) ghost.
        """
        corners = [
            self._find_open_cell_near(0, 0),
            self._find_open_cell_near(self.width - 1, 0),
            self._find_open_cell_near(0, self.height - 1),
        ]
        ghosts = [
            Ghost(pos, self.player, aggressive=False, maze=self.maze)
            for pos in corners
        ]
        bottom_right = self._find_open_cell_near(self.width - 1, self.height - 1)
        ghosts.append(
            Ghost(bottom_right, self.player, aggressive=True, maze=self.maze)
        )
        return ghosts

    def _create_gums(self) -> List[List[Optional[object]]]:
        """Fill the maze with pacgums, and super-pacgums on the 4 corners.

        Blocked cells (the '42' pattern, value 15) get no gum at all.
        """
        corners = {
            self._find_open_cell_near(0, 0),
            self._find_open_cell_near(self.width - 1, 0),
            self._find_open_cell_near(0, self.height - 1),
            self._find_open_cell_near(self.width - 1, self.height - 1),
        }
        grid: List[List[Optional[object]]] = []
        for y in range(self.height):
            row: List[Optional[object]] = []
            for x in range(self.width):
                if self.maze[y][x] == _BLOCKED_CELL:
                    row.append(None)
                elif (x, y) in corners:
                    row.append(SuperPacgum((x, y)))
                else:
                    row.append(Pacgum((x, y)))
            grid.append(row)
        return grid
