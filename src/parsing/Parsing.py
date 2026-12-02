from typing import Any, Dict
import copy
import json

from ..game_score.GameScore import DEFAULT_SCORE_FILE


class ConfigError(Exception):
    """
    The configuration file cannot be read or is not valid JSON.
    The message is meant to be shown to the user as is.
    """


class Parsing:
    def __init__(self, config: str) -> None:
        """
        Prepare the parser and the table of default values.

        Args:
            config: path of the configuration file to read.
        """
        self.config = config
        self.default: Dict[str, Any] = {
            "highscore_filename": DEFAULT_SCORE_FILE,
            "level": [{"width": 20, "height": 20}],
            "lives": 3,
            "points_per_pacgum": 10,
            "points_per_super_pacgum": 50,
            "points_per_ghost": 200,
            "seed": 42,
            "level_max_time": 90,
        }

    @staticmethod
    def _is_comment(line: str) -> bool:
        """
        A comment is a whole line whose first non-blank characters are
        `#` or `//`. Indentation before the marker is allowed.
        """
        stripped = line.lstrip()
        return stripped.startswith("#") or stripped.startswith("//")

    def parse_config(self) -> Dict[str, Any]:
        """
        Read the configuration file and return it as a dict.
        Comment lines are blanked (not removed) before parsing, so the
        line numbers of a JSON error match the original file.
        A file we cannot read or parse raises ConfigError. A file that
        parses but has the wrong shape (or only comments) gives the
        default values instead, with a message.
        """
        try:
            with open(self.config, "r", encoding="utf-8") as f:
                lines = f.readlines()
        except OSError as exc:
            reason = exc.strerror or str(exc)
            raise ConfigError(
                f"cannot read '{self.config}': {reason}") from exc
        except UnicodeDecodeError as exc:
            raise ConfigError(
                f"'{self.config}' is not a valid UTF-8 text file"
            ) from exc
        if not lines:
            raise ConfigError(f"'{self.config}' is empty")

        text = "\n".join("" if self._is_comment(line) else line.rstrip("\n")
                         for line in lines)
        if not text.strip():
            print("Empty JSON data: using default values")
            return copy.deepcopy(self.default)

        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            raise ConfigError(
                f"invalid JSON in '{self.config}': {exc.msg} "
                f"(line {exc.lineno}, column {exc.colno})"
            ) from exc
        except RecursionError as exc:
            raise ConfigError(
                f"invalid JSON in '{self.config}': nested too deeply"
            ) from exc

        if not isinstance(data, dict):
            print(f"Invalid configuration in '{self.config}': the JSON root "
                  "must be an object, using default values")
            return copy.deepcopy(self.default)
        return data
