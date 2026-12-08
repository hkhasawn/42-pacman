"""Load JSON settings, validate defaults, and model immutable configuration."""

import json
import sys
from dataclasses import dataclass
from collections.abc import Mapping
from typing import Any


DEFAULT_LEVEL = {"width": 21, "height": 15}
MAX_MAZE_WIDTH = 51
MAX_MAZE_HEIGHT = 41
MAX_LEVELS = 100
DEFAULT_CONFIG: dict[str, Any] = {
    "highscore_filename": "highscores.json",
    "level": [DEFAULT_LEVEL.copy() for _ in range(10)],
    "lives": 3,
    "points_per_pacgum": 10,
    "points_per_super_pacgum": 50,
    "points_per_ghost": 200,
    "seed": 42,
    "level_max_time": 90,
    "super_duration": 5,
    "ghost_move_interval_ms": 300,
    "respawn_protection_ms": 1500,
    "ghost_eaten_delay_ms": 3000,
    "window_width": 1000,
    "window_height": 650,
    "player_move_interval_ms": 140,
    "player_boost_interval_ms": 70,
}


@dataclass(frozen=True)
class LevelConfig:
    """A validated immutable set of maze dimensions."""

    width: int
    height: int


@dataclass(frozen=True)
class GameConfig:
    """Validated game settings shared by the game and presentation."""

    highscore_filename: str
    level: tuple[LevelConfig, ...]
    lives: int
    points_per_pacgum: int
    points_per_super_pacgum: int
    points_per_ghost: int
    seed: int
    level_max_time: int
    pacgum: int = 0
    super_duration: int = 5
    ghost_move_interval_ms: int = 300
    respawn_protection_ms: int = 1500
    ghost_eaten_delay_ms: int = 3000
    window_width: int = 680
    window_height: int = 610
    player_move_interval_ms: int = 140
    player_boost_interval_ms: int = 70

    @classmethod
    def from_mapping(cls, data: Mapping[str, Any]) -> "GameConfig":
        """Convert validated settings into a typed immutable snapshot."""
        return cls(
            highscore_filename=data["highscore_filename"],
            level=tuple(LevelConfig(**item) for item in data["level"]),
            lives=data["lives"],
            points_per_pacgum=data["points_per_pacgum"],
            points_per_super_pacgum=data["points_per_super_pacgum"],
            points_per_ghost=data["points_per_ghost"],
            seed=data["seed"],
            level_max_time=data["level_max_time"],
            pacgum=data.get("pacgum", 0),
            super_duration=data.get("super_duration", 5),
            ghost_move_interval_ms=data.get("ghost_move_interval_ms", 300),
            respawn_protection_ms=data.get("respawn_protection_ms", 1500),
            ghost_eaten_delay_ms=data.get("ghost_eaten_delay_ms", 3000),
            window_width=data.get("window_width", 1000),
            window_height=data.get("window_height", 650),
            player_move_interval_ms=data.get(
                "player_move_interval_ms", 140
            ),
            player_boost_interval_ms=data.get(
                "player_boost_interval_ms", 70
            ),
        )


INTEGER_LIMITS: dict[str, tuple[int, int]] = {
    "lives": (1, 99),
    "seed": (0, 2**32 - 1),
    "level_max_time": (1, 3600),
    "points_per_pacgum": (0, 1000000),
    "points_per_super_pacgum": (0, 1000000),
    "points_per_ghost": (0, 1000000),
    "super_duration": (1, 60),
    "ghost_move_interval_ms": (50, 3000),
    "respawn_protection_ms": (0, 30000),
    "ghost_eaten_delay_ms": (0, 30000),
    "window_width": (320, 4096),
    "window_height": (240, 4096),
    "player_move_interval_ms": (25, 3000),
    "player_boost_interval_ms": (25, 3000),
}


def warn(message: str) -> None:
    """Send configuration diagnostics to standard error."""
    print(message, file=sys.stderr)


def strip_json_comments(content: str) -> str:
    """Remove #, //, and block comments outside quoted JSON strings."""
    result: list[str] = []
    index = 0
    in_string = False
    escaped = False
    while index < len(content):
        char = content[index]
        next_char = content[index + 1] if index + 1 < len(content) else ""
        if in_string:
            result.append(char)
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
            index += 1
            continue
        if char == '"':
            in_string = True
            result.append(char)
            index += 1
            continue
        if char == "#" or (char == "/" and next_char == "/"):
            while index < len(content) and content[index] != "\n":
                index += 1
            continue
        if char == "/" and next_char == "*":
            index += 2
            while index < len(content) and content[index:index + 2] != "*/":
                if content[index] == "\n":
                    result.append("\n")
                index += 1
            if index == len(content):
                raise ValueError("Unclosed block comment")
            index += 2
            continue
        result.append(char)
        index += 1
    return "".join(result)


def valid_int(
    data: dict[str, Any], key: str, default: int, minimum: int = 1,
    maximum: int | None = None
) -> int:
    """Return a valid integer or its safe default, with a warning."""
    value = data.get(key, default)
    if (type(value) is not int or value < minimum
            or (maximum is not None and value > maximum)):
        warn(f"Invalid {key}, using default {default}")
        return default
    return value


def valid_levels(value: Any) -> list[dict[str, int]]:
    """Validate levels and ensure at least ten usable levels."""
    if not isinstance(value, list) or not value:
        warn("Invalid or empty level list; using default levels")
        return [DEFAULT_LEVEL.copy() for _ in range(10)]

    levels: list[dict[str, int]] = []
    if len(value) > MAX_LEVELS:
        warn(f"Too many levels; using the first {MAX_LEVELS}")
        value = value[:MAX_LEVELS]

    for index, item in enumerate(value, start=1):
        if not isinstance(item, dict):
            warn(f"Invalid level {index}; using default dimensions")
            levels.append(DEFAULT_LEVEL.copy())
            continue

        width = valid_int(
            item, "width", DEFAULT_LEVEL["width"], 5, MAX_MAZE_WIDTH
        )
        height = valid_int(
            item, "height", DEFAULT_LEVEL["height"], 5, MAX_MAZE_HEIGHT
        )

        levels.append({
            "width": width,
            "height": height,
        })

    if len(levels) < 10:
        warn("Fewer than 10 levels; adding default levels")
        levels.extend(
            DEFAULT_LEVEL.copy()
            for _ in range(10 - len(levels))
        )

    return levels


def load_config(filename: str) -> dict[str, Any]:
    """Read documented comment styles and substitute safe defaults."""
    config: dict[str, Any] = {
        **DEFAULT_CONFIG,
        "level": [item.copy() for item in DEFAULT_CONFIG["level"]],
    }
    try:
        with open(filename, "r", encoding="utf-8") as file:
            content = strip_json_comments(file.read())
        data: Any = json.loads(content)
    except (OSError, UnicodeError, ValueError) as error:
        warn(f"Cannot load configuration ({error}); using defaults")
        return config

    if not isinstance(data, dict):
        warn("Invalid configuration: expected an object; using defaults")
        return config

    for key, (minimum, maximum) in INTEGER_LIMITS.items():
        config[key] = valid_int(
            data, key, DEFAULT_CONFIG[key], minimum, maximum
        )

    if "pacgum" in data:
        config["pacgum"] = valid_int(
            data, "pacgum", 0, 0,
            MAX_MAZE_WIDTH * MAX_MAZE_HEIGHT
        )

    highscore = data.get("highscore_filename", config["highscore_filename"])
    if not isinstance(highscore, str) or not highscore.strip():
        warn("Invalid highscore_filename, using default")
    else:
        config["highscore_filename"] = highscore.strip()

    config["level"] = valid_levels(data.get("level", DEFAULT_CONFIG["level"]))
    return config
