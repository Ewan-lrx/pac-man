from typing import Any, Callable, Dict, List, Optional
from mazegenerator import MazeGenerator
from ..maze.Maze import Maze
from ..entities.player.Player import Player
from ..entities.ghost.Ghost import Ghost
from ..entities.pacgums.pacgum import Pacgum
from ..entities.pacgums.super_pacgum import SuperPacgum
from ..game_score.GameScore import DEFAULT_SCORE_FILE

Gum = Any
MIN_LEVEL_DIM = 8
MAX_LEVEL_DIM = 50
DEFAULT_LEVEL_DIM = 20
GHOST_RESPAWN_DELAY = 5.0
GHOST_VULNERABLE_TIME = 8.0
MIN_LEVEL_COUNT = 10


def _to_int(value: Any) -> int:
    """
    Return `value` as an int, accepting only real integers: a JSON
    `true`, a string like "5" or a float like 2.7 is not an integer and
    is rejected (3.0 is accepted, it is a whole number).
    """
    if isinstance(value, bool):
        raise ValueError("expected an integer, got a boolean")
    if isinstance(value, int):
        return value
    if isinstance(value, float) and value.is_integer():
        return int(value)
    raise ValueError("expected an integer")


def _clamp_dimension(level: Dict[str, Any], key: str, index: int,
                     say: Callable[[str], None]) -> int:
    """
    Read one width/height of a level and clip it into
    [MIN_LEVEL_DIM, MAX_LEVEL_DIM]. Missing or non-integer values fall
    back to DEFAULT_LEVEL_DIM; out-of-range values are clipped to the
    nearest bound instead of being discarded, so a config asking for an
    oversized maze still gets *a* maze, just a sane size.
    """
    if key not in level:
        say(f"Missing {key} for level {index}, "
            f"using default: {DEFAULT_LEVEL_DIM}")
        return DEFAULT_LEVEL_DIM
    value = level[key]
    try:
        casted = _to_int(value)
    except ValueError:
        say(f"Invalid {key} for level {index} ({repr(value)[:40]}), "
            f"using default: {DEFAULT_LEVEL_DIM}")
        return DEFAULT_LEVEL_DIM
    if casted < MIN_LEVEL_DIM:
        say(f"Level {index} {key}={casted} too small, "
            f"clamped to {MIN_LEVEL_DIM}")
        return MIN_LEVEL_DIM
    if casted > MAX_LEVEL_DIM:
        say(f"Level {index} {key}={casted} too large, "
            f"clamped to {MAX_LEVEL_DIM}")
        return MAX_LEVEL_DIM
    return casted


def validate_levels(levels: Any, quiet: bool = False) -> List[Dict[str, int]]:
    """
    Turn whatever the config holds under "level" into a clean list of
    {"width", "height"} dicts, never raising (spec V.3: "clamp to safe
    defaults, log a clear message, and continue"). Anything that is not
    a non-empty list gives MIN_LEVEL_COUNT default levels; a level that
    is not an object gets the default size. A list shorter than
    MIN_LEVEL_COUNT is completed with default levels. `quiet=True`
    silences the messages (used to size the window before the game
    itself validates).
    """
    def say(message: str) -> None:
        if not quiet:
            print(message)

    default = {"width": DEFAULT_LEVEL_DIM, "height": DEFAULT_LEVEL_DIM}
    if not isinstance(levels, list) or not levels:
        say(f"Invalid 'level' ({repr(levels)[:40]}): expected a non-empty "
            f"list, using {MIN_LEVEL_COUNT} default "
            f"{DEFAULT_LEVEL_DIM}x{DEFAULT_LEVEL_DIM} levels")
        return [dict(default) for _ in range(MIN_LEVEL_COUNT)]
    validated: List[Dict[str, int]] = []
    for index, level in enumerate(levels):
        if not isinstance(level, dict):
            say(f"Invalid level {index} ({repr(level)[:40]}): expected an "
                f"object with a width and a height, using default size")
            validated.append(dict(default))
            continue
        validated.append({
            "width": _clamp_dimension(level, "width", index, say),
            "height": _clamp_dimension(level, "height", index, say),
        })
    if len(validated) < MIN_LEVEL_COUNT:
        say(f"Only {len(validated)} level(s) configured, adding default "
            f"levels up to {MIN_LEVEL_COUNT}")
        while len(validated) < MIN_LEVEL_COUNT:
            validated.append(dict(default))
    return validated


class GameManager:
    def __init__(self, config: Dict[str, Any]) -> None:
        """
        Build the game state from a parsed config dict.
        Every value is validated and clamped to a safe default instead
        of raising, so a malformed config never crashes the program
        (spec V.3: "clamp to safe defaults, log a clear message, and
        continue").
        """
        self.highscore_file: str = self._get(config, "highscore_filename",
                                             DEFAULT_SCORE_FILE)
        self.lives: int = self._get(config, "lives", 3)
        self.levels: List[Dict[str, int]] = self._get(
            config, "level",
            [{"width": DEFAULT_LEVEL_DIM, "height": DEFAULT_LEVEL_DIM}]
        )
        self.pacgum_points: int = self._get(config, "points_per_pacgum", 10)
        self.super_pacgum_points: int = self._get(
            config, "points_per_super_pacgum", 50)
        self.ghost_points: int = self._get(config, "points_per_ghost", 200)
        self.seed: int = self._get(config, "seed", 42)
        self.level_max_time: int = self._get(config, "level_max_time", 90)
        self._validate_data()
        self.levels = validate_levels(self.levels)
        self.current_level: int = 0
        self.score: int = 0
        self.maze: Maze
        self.pacgums: List[List[Gum]] = []
        self.ghosts: List[Ghost] = []
        self.vulnerable_remaining = 0.0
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
            if hasattr(self, "player"):
                carried_lives = self.player.lives
            else:
                carried_lives = self.lives
            self.player = Player(spawn, lives=carried_lives)
            self.ghosts = self._create_ghosts(self.player)
            self.vulnerable_remaining = 0.0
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
                self._make_ghosts_vulnerable()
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
            if ghost.is_eaten:
                continue
            other_positions = {g.cur_pos for g in self.ghosts
                               if g is not ghost and not g.is_eaten}
            ghost.move(other_positions)
        return self._resolve_ghost_collisions(invu)

    def update_timers(self, dt: float) -> None:
        """
        Advance the two ghost timers by `dt` seconds. Called every frame
        by the game loop (not on the ghost tick), so the durations are
        real seconds whatever the frame rate.
          - vulnerability: when it runs out, ghosts turn normal again;
          - respawn: an eaten ghost comes back to its corner once its
            delay is over AND the corner is free.
        """
        if self.vulnerable_remaining > 0:
            self.vulnerable_remaining = max(
                0.0, self.vulnerable_remaining - dt)
            if self.vulnerable_remaining == 0:
                for ghost in self.ghosts:
                    ghost.is_vulnerable = False
        for ghost in self.ghosts:
            if not ghost.is_eaten:
                continue
            ghost.respawn_remaining = max(
                0.0, ghost.respawn_remaining - dt)
            if ghost.respawn_remaining == 0 and self._corner_is_free(ghost):
                ghost.respawn()

    def _make_ghosts_vulnerable(self) -> None:
        """
        Make every ghost still on the board edible, and (re)start the
        vulnerability countdown. Eaten ghosts are skipped: they come
        back as normal ghosts.
        """
        for ghost in self.ghosts:
            if not ghost.is_eaten:
                ghost.is_vulnerable = True
        self.vulnerable_remaining = GHOST_VULNERABLE_TIME

    def _corner_is_free(self, ghost: Ghost) -> bool:
        """
        True if nobody stands on `ghost`'s home corner. Respawning on
        top of the player would cost them a life for nothing, and on top
        of another ghost would glue the two together (same position +
        same player = same deterministic moves, forever).
        """
        if self.player.cur_pos == ghost.start_pos:
            return False
        return all(other.is_eaten or other.cur_pos != ghost.start_pos
                   for other in self.ghosts if other is not ghost)

    def _resolve_ghost_collisions(self, invu: bool) -> Optional[str]:
        """
        Check every ghost against the player's current cell.
        A vulnerable ghost touching the player is eaten (score, then it
        leaves the board until `update_timers` respawns it); a normal
        ghost costs the player a life.
        Shared by `move_player` and `tick_ghosts` so both trigger the
        exact same rules.
        """
        for ghost in self.ghosts:
            if ghost.is_eaten or ghost.cur_pos != self.player.cur_pos:
                continue
            if ghost.is_vulnerable:
                self.score += self.ghost_points
                ghost.eat(GHOST_RESPAWN_DELAY)
            elif not invu and not self.player.lose_life():
                return "game_over"
        return None

    @staticmethod
    def _get(config: Dict[str, Any], key: str, default: Any) -> Any:
        """
        Read `key` from the config, or the default (with a message) if
        it is missing.
        """
        if key not in config:
            print(f"Missing key '{key}', using default: {default}")
            return default
        return config[key]

    def _validate_data(self) -> None:
        """
        Clamp every config value to a safe default when invalid.
        """
        name = self.highscore_file
        if isinstance(name, str) and name.strip():
            self.highscore_file = name.strip()
        else:
            print(f"Invalid value {name!r} (expected a file name), "
                  f"using default: {DEFAULT_SCORE_FILE}")
            self.highscore_file = DEFAULT_SCORE_FILE
        self.lives = self._safe_int(self.lives, 3, lambda v: v > 0)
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
        Check that `value` is an integer accepted by `is_valid`, else
        fall back to `default` with a message. Catches both bad types
        (string, boolean, 2.7...) and bad values (zero, negative...).
        """
        try:
            casted = _to_int(value)
            if not is_valid(casted):
                raise ValueError(f"{casted} is out of the allowed range")
            return casted
        except ValueError as exc:
            print(f"Invalid value {repr(value)[:40]} ({exc}), "
                  f"using default: {default}")
            return default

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
