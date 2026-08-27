import sys
from src.parsing.Parsing import Parsing
from src.game_manager.GameManager import GameManager

def main() -> None:
    try:
        if len(sys.argv) != 2:
            print("ERROR: wrong arguments provided\n",
                  "Expected python3 pac-man.py [config.json]")
            return
        parser = Parsing(sys.argv[1])
        game_manager = GameManager(parser.parse_config())
    except Exception as e:
        print(f"ERROR: {e}")
        return


if __name__ == "__main__":
    main()
