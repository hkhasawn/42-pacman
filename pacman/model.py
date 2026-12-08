"""Typed gameplay status and event identifiers."""

from enum import Enum


class GameStatus(str, Enum):
    """All states that a game session may enter."""

    READY = "ready"
    PLAYING = "playing"
    PAUSED = "paused"
    WIN = "win"
    GAME_OVER = "game_over"
    ERROR = "error"


class GameEvent(str, Enum):
    """Events produced by collisions in a simulation step."""

    NONE = "none"
    PLAYER_HIT = "player_hit"
    GHOST_EATEN = "ghost_eaten"
