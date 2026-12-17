import os
import sys
from typing import Any, Dict, Optional, Tuple
from src.parsing.Parsing import Parsing
from src.game_loop.Engine import Engine
from src.game_loop.GameLoop import GameLoop
from src.graphic.screens.PlayingState import CELL_SIZE, HUD_HEIGHT
from src.game_manager.GameManager import validate_levels


def _window_size(config: Dict[str, Any]) -> Tuple[int, int]:
    """Size the window to fit the LARGEST level, not just the first one.

    Levels can have very different dimensions (spec VI.7 allows a
    different maze per level), and the window is only created once, so
    it must be big enough for whichever level ends up the biggest. The
    levels go through the same validation as in the game (silently, the
    game reports the problems itself), so whatever the config holds this
    never fails and never asks for an absurd size. GameLoop then shrinks
    the window if it would not fit on the screen.
    """
    levels = validate_levels(config.get("level"), quiet=True)
    columns = max(level["width"] for level in levels)
    rows = max(level["height"] for level in levels)
    return (max(columns * CELL_SIZE, 200),
            max(rows * CELL_SIZE + HUD_HEIGHT, 200))


def _packaged_config() -> Optional[str]:
    """Config file of a packaged game started without any argument.

    The packaged build (`make package`) is started by the platform or by
    a double click, with no way to pass a file name. In that case only,
    it uses the `config.json` shipped next to the executable and works
    from that folder, so the relative files named in the configuration
    (the highscores) live there too. Returns None when running from the
    sources, or when an argument was given: the usual rule applies
    (exactly one argument, the configuration file).
    """
    if getattr(sys, "frozen", False) and len(sys.argv) == 1:
        os.chdir(os.path.dirname(os.path.abspath(sys.executable)))
        return "config.json"
    return None


def main() -> None:
    """
    Entry point of the game.

    Take the configuration file from the command line (or, for the packaged
    build started without argument, the config.json next to the executable),
    parse it, size the window, then run the game loop. A wrong number of
    arguments or any error is reported as a single "ERROR: ..." line, never
    as a traceback.
    """
    try:
        config_file = _packaged_config()
        if config_file is None:
            if len(sys.argv) != 2:
                print("ERROR: wrong arguments provided\n",
                      "Expected python3 pac-man.py [config.json]")
                return
            config_file = sys.argv[1]
        parser = Parsing(config_file)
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
