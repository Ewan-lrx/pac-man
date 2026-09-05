from typing import Any, Callable, Dict, List, Optional
from mazegenerator import MazeGenerator
from ..maze.Maze import Maze
from ..entities.player.Player import Player
from ..entities.ghost.Ghost import Ghost
from ..entities.pacgums.pacgum import Pacgum
from ..entities.pacgums.super_pacgum import SuperPacgum

Gum = Any

# Sane bounds for a single level's width/height, in cells. Keeps the
# window a reasonable size and avoids pathologically slow maze
# generation/rendering from a mistyped or malicious config value.
MIN_LEVEL_DIM = 8
MAX_LEVEL_DIM = 50


class GameManager:
    def __init__(self, config: Dict[str, Any]) -> None:
        """
        Build the game state from a parsed config dict.
        Every value is validated and clamped to a safe default instead
        of raising, so a malformed config never crashes the program
        (spec V.3: "clamp to safe defaults, log a clear message, and
        continue").
        """
        self.highscore_file: str = config.get("highscore_filename",
                                              "highscore")
        self.lives: int = config.get("lives", 3)
        self.levels: List[Dict[str, int]] = config.get(
            "level", [{"width": 20, "height": 20}]
        )
        self.pacgum_points: int = config.get("points_per_pacgum", 10)
        self.super_pacgum_points: int = config.get("points_per_super_pacgum",
                                                   50)
        self.ghost_points: int = config.get("points_per_ghost", 200)
        self.seed: int = config.get("seed", 42)
        self.level_max_time: int = config.get("level_max_time", 90)
        self._validate_data()
        self.levels = self._validate_levels(self.levels)

        self.current_level: int = 0
        self.score: int = 0
        self.maze: Maze
        self.pacgums: List[List[Gum]] = []
        self.ghosts: List[Ghost] = []
        # Declared (not assigned) here: always set by _load_level below,
        # or __init__ never completes (the exception propagates).
        self.player: Player

        self._load_level(self.current_level)

    def _load_level(self, index: int) -> None:
        """
        Generate the maze for level `index` and (re)populate entities.
        Levels after the first always use a fresh random seed (seed=0),
        so the maze is only ever generated when the player actually
        reaches that level, matching the "each subsequent level is a
        maze randomly generated" requirement (spec VI.1).
        """
        try:
            level = self.levels[index]
            width = int(level["width"])
            height = int(level["height"])
            level_seed = self.seed if index == 0 else 0
            maze_gen = MazeGenerator(
                size=(width, height),
                perfect=False,
                seed=level_seed,
            )
            self.maze = Maze(maze_gen.maze)
            spawn = self.maze.find_open_cell_near(
                self.maze.width // 2, self.maze.height // 2
            )
            # Carry over remaining lives across levels (spec VI.7); only
            # the very first call (from __init__) has no prior player yet.
            if hasattr(self, "player"):
                carried_lives = self.player.lives
            else:
                carried_lives = self.lives
            self.player = Player(spawn, lives=carried_lives)
            self.ghosts = self._create_ghosts(self.player)
            self.pacgums = self._create_gums()
        except Exception as exc:
            print(f"ERROR: unable to load level {index}: {exc}")
            raise

    def next_level(self) -> bool:
        """
        Advance to the next level, if any (spec VI.7: "If the player
        completes a level, they move to the next level").

        Returns True if a new level was loaded (game continues), False
        if the player just cleared the final level (the whole game is
        won — spec VI.2: "Wins the game when all levels are completed").
        Score and remaining lives persist across the call.
        """
        if self.current_level + 1 >= len(self.levels):
            return False
        self.current_level += 1
        self._load_level(self.current_level)
        return True

    def move_player(self, direction: str, invu: bool) -> str:
        """
        Advance the player one cell and resolve all resulting collisions.
        This is the single entry point the UI layer should call on every
        directional key press. Returns a short status for it to react to:
            "blocked"        - a wall stopped the move, nothing happened
            "moved"          - the player moved, game continues
            "game_over"      - the player lost their last life
            "level_complete" - every pacgum on this level has been eaten
        """
        if not self.player.move(direction, self.maze):
            return "blocked"
        x, y = self.player.cur_pos
        gum = self.pacgums[y][x]
        if gum is not None:
            is_super = isinstance(gum, SuperPacgum)
            if is_super:
                self.score += self.super_pacgum_points
            else:
                self.score += self.pacgum_points
            if is_super:
                for ghost in self.ghosts:
                    ghost.is_vulnerable = True
            self.pacgums[y][x] = None
        if self._resolve_ghost_collisions(invu) == "game_over":
            return "game_over"
        if all(cell is None for row in self.pacgums for cell in row):
            return "level_complete"
        return "moved"

    def tick_ghosts(self, invu: bool) -> Optional[str]:
        """
        Advance every ghost by one cell and resolve any collision.
        Meant to be called by the game loop on a fixed timer, independent
        of player input (ghosts move on their own between key presses).
        Ghosts are moved one at a time, each one avoiding every other
        ghost's current cell (including those already moved this same
        tick), which prevents two ghosts from ever landing on the same
        cell and getting permanently stuck moving in lockstep.
        Returns "game_over" if this caused the player to lose their last
        life, None otherwise.
        """
        for ghost in self.ghosts:
            other_positions = {g.cur_pos for g in self.ghosts
                               if g is not ghost}
            ghost.move(other_positions)
        return self._resolve_ghost_collisions(invu)

    def _resolve_ghost_collisions(self, invu: bool) -> Optional[str]:
        """
        Check every ghost against the player's current cell.
        A vulnerable ghost touching the player is eaten (score + instant
        respawn at its corner); a normal ghost costs the player a life.
        Shared by `move_player` and `tick_ghosts` so both trigger the
        exact same rules.
        """
        for ghost in self.ghosts:
            if ghost.cur_pos != self.player.cur_pos:
                continue
            if ghost.is_vulnerable:
                self.score += self.ghost_points
                ghost.is_vulnerable = False
                # TODO: respawn after a delay (5-10s) instead of instantly,
                # once PlayingState's clock exposes a per-ghost timer
                # (spec VI.3).
                ghost.cur_pos = ghost.start_pos
            elif not invu and not self.player.lose_life():
                return "game_over"
        return None

    def _validate_data(self) -> None:
        """
        Clamp every config value to a safe default when invalid.
        """
        self.highscore_file = self._safe_str(
            self.highscore_file, "highscore", lambda v: bool(v)
        )
        self.lives = self._safe_int(self.lives, 3, lambda v: v > 0)
        if not self.levels:
            print("Invalid levels, switching to default: width 20, height 20")
            self.levels = [{"width": 20, "height": 20}]
        self.pacgum_points = self._safe_int(self.pacgum_points,
                                            10, lambda v: v > 0)
        self.super_pacgum_points = self._safe_int(
            self.super_pacgum_points, 50, lambda v: v > 0
        )
        self.ghost_points = self._safe_int(self.ghost_points,
                                           200, lambda v: v > 0)
        self.seed = self._safe_int(self.seed, 42, lambda v: v >= 0)
        self.level_max_time = self._safe_int(
            self.level_max_time, 90, lambda v: v > 0
        )

    @staticmethod
    def _safe_int(value: Any, default: int,
                  is_valid: Callable[[int], bool]) -> int:
        """
        Cast `value` to int and check it with `is_valid`, else fall back.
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
    def _safe_str(value: Any, default: str,
                  is_valid: Callable[[Any], bool]) -> str:
        """
        Same idea as `_safe_int`, for plain values like filenames.
        """
        try:
            if not is_valid(value):
                raise ValueError(f"{value} fails validation")
            return str(value)
        except (TypeError, ValueError) as exc:
            print(f"Invalid value {value!r} ({exc}), using default: {default}")
            return default

    @staticmethod
    def _validate_levels(levels: List[Dict[str, int]]) -> List[Dict[str, int]]:
        """
        Clamp every level's width/height into [MIN_LEVEL_DIM, MAX_LEVEL_DIM].

        Missing or non-numeric values fall back to 20; numeric values
        outside the allowed range are clipped to the nearest bound
        instead of being discarded outright, so a config asking for an
        oversized maze still gets *a* maze, just capped to a sane size
        (spec V.3: "clamp to safe defaults... and continue").
        """
        validated = []
        for index, level in enumerate(levels):
            width = GameManager._clamp_dimension(
                level.get("width"), index, "width"
            )
            height = GameManager._clamp_dimension(
                level.get("height"), index, "height"
            )
            validated.append({"width": width, "height": height})
        return validated

    @staticmethod
    def _clamp_dimension(value: Any, index: int, label: str) -> int:
        """
        Cast one width/height value to int and clip it into range.
        """
        try:
            casted = int(value)
        except (TypeError, ValueError):
            print(
                f"Invalid {label} for level {index} ({value!r}), "
                f"using default: 20"
            )
            return 20
        if casted < MIN_LEVEL_DIM:
            print(
                f"Level {index} {label}={casted} too small, "
                f"clamped to {MIN_LEVEL_DIM}"
            )
            return MIN_LEVEL_DIM
        if casted > MAX_LEVEL_DIM:
            print(
                f"Level {index} {label}={casted} too large, "
                f"clamped to {MAX_LEVEL_DIM}"
            )
            return MAX_LEVEL_DIM
        return casted

    def _create_ghosts(self, player: Player) -> List[Ghost]:
        """
        Create the 4 ghosts, one per corner.
        Top-left, top-right and bottom-left get a randomly-moving ghost;
        bottom-right gets an aggressive (player-seeking) ghost.
        """
        corners = [
            self.maze.find_open_cell_near(0, 0),
            self.maze.find_open_cell_near(self.maze.width - 1, 0),
            self.maze.find_open_cell_near(0, self.maze.height - 1),
        ]
        ghosts = [
            Ghost(pos, player, aggressive=False,
                  maze=self.maze) for pos in corners
        ]
        bottom_right = self.maze.find_open_cell_near(
            self.maze.width - 1, self.maze.height - 1
        )
        ghosts.append(Ghost(bottom_right, player,
                            aggressive=True, maze=self.maze))
        return ghosts

    def _create_gums(self) -> List[List[Gum]]:
        """
        Fill the maze with pacgums, and super-pacgums on the 4 corners.
        Blocked cells (the '42' pattern) get no gum at all.
        """
        corners = {
            self.maze.find_open_cell_near(0, 0),
            self.maze.find_open_cell_near(self.maze.width - 1, 0),
            self.maze.find_open_cell_near(0, self.maze.height - 1),
            self.maze.find_open_cell_near(self.maze.width - 1,
                                          self.maze.height - 1),
        }
        grid: List[List[Gum]] = []
        for y in range(self.maze.height):
            row: List[Gum] = []
            for x in range(self.maze.width):
                if self.maze.is_blocked_cell(x, y):
                    row.append(None)
                elif (x, y) in corners:
                    row.append(SuperPacgum((x, y)))
                else:
                    row.append(Pacgum((x, y)))
            grid.append(row)
        return grid
