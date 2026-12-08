"""Typed persistent high-score table with atomic JSON saves."""

import json
import os
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

MAX_HIGHSCORES = 10
MAX_NAME_LENGTH = 10


def is_valid_name(name: object) -> bool:
    """Accept 1-10 nonblank alphanumeric characters or spaces."""
    return (
        isinstance(name, str)
        and 1 <= len(name) <= MAX_NAME_LENGTH
        and name.strip() != ""
        and all(char.isalnum() or char == " " for char in name)
    )


def is_valid_score(score: object) -> bool:
    """Accept non-negative integer scores, but not booleans."""
    return (isinstance(score, int) and not isinstance(score, bool)
            and score >= 0)


def is_valid_name_char(char: str) -> bool:
    """Allow a single ASCII alphanumeric character or a space in the UI."""
    return len(char) == 1 and char.isascii() and (
        char.isalnum() or char == " "
    )


@dataclass(frozen=True)
class HighScoreEntry:
    """One validated player name and its accumulated points."""

    name: str
    score: int

    def to_dict(self) -> dict[str, Any]:
        """Convert one typed entry to the on-disk representation."""
        return {"name": self.name, "score": self.score}


class HighScoreTable:
    """Own the persistent top-ten ranking and its disk operations."""

    def __init__(self, filename: str) -> None:
        """Remember the score file and start with an empty ranking."""
        self.filename = filename
        self.entries: list[HighScoreEntry] = []

    def load(self) -> list[HighScoreEntry]:
        """Load valid entries while ignoring missing or corrupt data."""
        try:
            with Path(self.filename).open("r", encoding="utf-8") as file:
                data: Any = json.load(file)
        except FileNotFoundError:
            self.entries = []
            return self.entries
        except (OSError, json.JSONDecodeError, UnicodeError) as error:
            print(f"Could not load highscores: {error}", file=sys.stderr)
            self.entries = []
            return self.entries

        if not isinstance(data, list):
            print(
                "Could not load highscores: expected a JSON list.",
                file=sys.stderr
            )
            self.entries = []
            return self.entries

        entries: list[HighScoreEntry] = []
        for item in data:
            if not isinstance(item, dict):
                continue
            name, score = item.get("name"), item.get("score")
            if is_valid_name(name) and is_valid_score(score):
                if isinstance(name, str) and isinstance(score, int):
                    entries.append(HighScoreEntry(name, score))
        self.entries = sorted(
            entries, key=lambda item: item.score, reverse=True
        )[:MAX_HIGHSCORES]
        return self.entries

    def add(self, name: str, score: int) -> bool:
        """Keep the best ten scores after adding a validated entry."""
        if not is_valid_name(name) or not is_valid_score(score):
            return False
        self.entries.append(HighScoreEntry(name, score))
        self.entries.sort(key=lambda item: item.score, reverse=True)
        self.entries = self.entries[:MAX_HIGHSCORES]
        return True

    def save(self) -> bool:
        """Atomically write the validated table into its target file."""
        temporary_path: str | None = None
        try:
            path = Path(self.filename)
            path.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(
                mode="w", encoding="utf-8", dir=path.parent,
                prefix=".pacman-score-", suffix=".tmp", delete=False
            ) as file:
                temporary_path = file.name
                json.dump(
                    [entry.to_dict() for entry in self.entries],
                    file, indent=2, ensure_ascii=False
                )
            os.replace(temporary_path, path)
        except OSError as error:
            print(f"Could not save highscores: {error}", file=sys.stderr)
            return False
        finally:
            if temporary_path is not None:
                try:
                    Path(temporary_path).unlink(missing_ok=True)
                except OSError:
                    pass
        return True


def load_highscores(filename: str) -> list[dict[str, Any]]:
    """Provide the legacy mapping interface for the presentation layer."""
    return [entry.to_dict() for entry in HighScoreTable(filename).load()]


def save_highscore(filename: str, name: str, score: int) -> bool:
    """Validate one submitted score and save it into the top-ten table."""
    if not is_valid_name(name):
        print(
            "Invalid player name. Use 1-10 letters, digits, or spaces.",
            file=sys.stderr
        )
        return False
    if not is_valid_score(score):
        print(
            "Invalid score. The score must be a non-negative integer.",
            file=sys.stderr
        )
        return False
    table = HighScoreTable(filename)
    table.load()
    table.add(name, score)
    return table.save()
