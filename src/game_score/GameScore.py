import json
import re
from pathlib import Path
from typing import Any, Dict, List

MAX_NAME_LENGTH = 10
MAX_ENTRIES = 10
DEFAULT_SCORE_FILE = "highscores.json"
_NAME_SANITIZE_RE = re.compile(r"[^a-zA-Z0-9 ]")


def score_path_from_config(config: Dict[str, Any]) -> str:
    """
    Return the highscore file path from the parsed config dict, or the
    default one when the key is missing or isn't a usable string.
    Shared by every screen that reads or writes the highscores, so the
    file is resolved the same way everywhere.
    """
    value = config.get("highscore_filename")
    if isinstance(value, str) and value.strip():
        return value.strip()
    return DEFAULT_SCORE_FILE


class GameScore:
    def __init__(self, score_path: str = DEFAULT_SCORE_FILE) -> None:
        """
        Load existing highscores from `score_path`, if any.
        """
        self.score_path = Path(score_path)
        self.scores: List[Dict[str, Any]] = []
        self._initialize()

    def _initialize(self) -> None:
        """
        Read and validate the highscore file, tolerating any error.
        Any problem (missing file, corrupt JSON, wrong structure) just
        leaves `self.scores` empty rather than crashing (spec V.5:
        "robust to file errors").
        """
        try:
            with open(self.score_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            if not isinstance(data, list):
                raise ValueError("JSON root must be a list")
            self.scores = self._parse_scores(data)
        except FileNotFoundError:
            return
        except (json.JSONDecodeError, ValueError) as exc:
            print(f"Error: invalid highscore file ({exc}), starting empty")
            self.scores = []
        except OSError as exc:
            print(f"Error: cannot read highscore file ({exc}), starting empty")
            self.scores = []

    @staticmethod
    def _clean_name(raw_name: Any) -> str:
        """
        Sanitize a player name: alphanumeric and spaces, max 10 chars.
        Shared by both loading from disk and adding a new score at
        runtime, so a name is validated identically either way (the
        original code only sanitized names coming from the file).
        """
        if not isinstance(raw_name, str):
            return "Anonymous"
        cleaned = _NAME_SANITIZE_RE.sub("", raw_name)[:MAX_NAME_LENGTH].strip()
        return cleaned if cleaned else "Anonymous"

    @staticmethod
    def _clean_score(raw_score: Any) -> int:
        """
        Validate a score: must be a non-negative int, not a bool.
        Raises ValueError if `raw_score` isn't a valid score, so the
        caller decides what to do with an invalid one.
        """
        if isinstance(raw_score, bool) or not isinstance(raw_score, int):
            raise ValueError(f"{raw_score!r} is not a valid score")
        if raw_score < 0:
            raise ValueError(f"{raw_score!r} is negative")
        return raw_score

    def _parse_scores(self, raw_scores: List[Any]) -> List[Dict[str, Any]]:
        """
        Validate a raw list of {"name", "score"} dicts from disk.
        """
        cleaned: List[Dict[str, Any]] = []
        for entry in raw_scores:
            if not isinstance(entry, dict):
                continue
            try:
                score = self._clean_score(entry.get("score"))
            except ValueError:
                continue
            name = self._clean_name(entry.get("name"))
            cleaned.append({"name": name, "score": score})
        return self._top(cleaned)

    @staticmethod
    def _top(entries: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Sort by score descending and keep only the top MAX_ENTRIES.
        """
        return sorted(entries, key=lambda e: e["score"],
                      reverse=True)[:MAX_ENTRIES]

    def add_score(self, name: str, score: int) -> List[Dict[str, Any]]:
        """
        Add a new entry, re-sort, and keep only the top 10 in memory.
        Name and score go through the exact same validation as entries
        loaded from disk. Returns the updated top-10 list; an invalid
        score is rejected (the list comes back unchanged).
        """
        try:
            clean_score = self._clean_score(score)
        except ValueError:
            return self.scores
        clean_name = self._clean_name(name)
        self.scores.append({"name": clean_name, "score": clean_score})
        self.scores = self._top(self.scores)
        return self.scores

    def save_score(self) -> None:
        """
        Persist the current top-10 highscores to disk.
        """
        try:
            with open(self.score_path, "w", encoding="utf-8") as f:
                json.dump(self.scores, f, indent=4)
        except (OSError, ValueError) as exc:
            print(f"Failed to save highscores: {exc}")
