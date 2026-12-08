"""Collision resolution without ghost pathfinding or time management."""

from pacman.cheat import CheatMode
from pacman.ghost import Ghost
from pacman.model import GameEvent
from pacman.player import Player


def check_collision(player: Player, ghost: Ghost) -> bool:
    """Return whether the player and ghost share a grid cell."""
    return player.x == ghost.x and player.y == ghost.y


def handle_collision(
    player: Player, ghost: Ghost, points: int,
    cheat: CheatMode, eaten_delay: float = 3.0
) -> GameEvent:
    """Resolve one collision using game and player properties."""
    if not check_collision(player, ghost) or ghost.eaten:
        return GameEvent.NONE
    if ghost.edible and ghost.get_eaten(eaten_delay):
        player.add_score(points)
        return GameEvent.GHOST_EATEN
    if player.is_invulnerable or cheat.is_invincible:
        return GameEvent.NONE
    player.lose_life()
    player.respawn()
    return GameEvent.PLAYER_HIT


def check_all_collisions(
    player: Player, ghosts: list[Ghost], points: int,
    cheat: CheatMode, eaten_delay: float = 3.0
) -> list[GameEvent]:
    """Resolve all collisions until an ordinary hit has occurred."""
    events: list[GameEvent] = []
    for ghost in ghosts:
        event = handle_collision(player, ghost, points, cheat, eaten_delay)
        if event is not GameEvent.NONE:
            events.append(event)
        if event is GameEvent.PLAYER_HIT:
            break
    return events
