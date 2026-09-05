import sys

from src.parsing.Parsing import Parsing
from src.game_loop.Engine import Engine
from src.game_loop.GameLoop import GameLoop
from src.graphic.screens.PlayingState import CELL_SIZE, HUD_HEIGHT
from src.game_manager.GameManager import MAX_LEVEL_DIM


def _window_size(config: dict) -> tuple:
    """Size the window to fit the LARGEST level, not just the first one.

    Levels can have very different dimensions (spec VI.7 allows a
    different maze per level), and the window is only created once, so
    it must be big enough for whichever level ends up the biggest.
    Each dimension is also capped at MAX_LEVEL_DIM — the same bound
    GameManager itself clamps to — so a pathological config value (e.g.
    a typo'd extra zero) can't make pygame try to open an absurd window.
    """
    try:
        levels = config.get("level", [{}])
        if not levels:
            raise ValueError("empty level list")
        max_width = max(int(lvl.get("width", 20)) for lvl in levels)
        max_height = max(int(lvl.get("height", 20)) for lvl in levels)
        max_width = min(max_width, MAX_LEVEL_DIM)
        max_height = min(max_height, MAX_LEVEL_DIM)
        width = max_width * CELL_SIZE
        height = max_height * CELL_SIZE + HUD_HEIGHT
        return (max(width, 200), max(height, 200))
    except (TypeError, ValueError):
        return (20 * CELL_SIZE, 20 * CELL_SIZE + HUD_HEIGHT)


def main() -> None:
    try:
        if len(sys.argv) != 2:
            print("ERROR: wrong arguments provided\n",
                  "Expected python3 pac-man.py [config.json]")
            return
        parser = Parsing(sys.argv[1])
        config = parser.parse_config()
        engine = Engine(config)
        width, height = _window_size(config)
        loop = GameLoop(engine, width=width, height=height)
        loop.run()
    except SystemExit:
        pass
    except Exception as e:
        print(f"ERROR: {e}")
        return


if __name__ == "__main__":
    main()
