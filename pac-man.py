import sys

from src.parsing.Parsing import Parsing
from src.game_loop.Engine import Engine
from src.game_loop.GameLoop import GameLoop
from src.graphic.screens.PlayingState import CELL_SIZE, HUD_HEIGHT


def _window_size(config: dict) -> tuple:
    """Size the window from the first level's dimensions, defensively."""
    try:
        level0 = config.get("level", [{}])[0]
        width = int(level0.get("width", 20)) * CELL_SIZE
        height = int(level0.get("height", 20)) * CELL_SIZE + HUD_HEIGHT
        return (max(width, 200), max(height, 200))
    except (TypeError, ValueError, IndexError):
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
