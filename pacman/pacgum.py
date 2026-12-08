import random

from pacman.ghost import Ghost
from pacman.player import Player
from pacman.maze import Grid, reachable_cells


def collect_pacgum(
    player: Player,
    pacgums: set[tuple[int, int]],
    points: int
) -> bool:
    """Collect a Pac-Gum at the player's position."""
    position = (player.x, player.y)

    if position not in pacgums:
        return False

    pacgums.remove(position)
    player.add_score(points)

    return True


def collect_super_pacgum(
    player: Player,
    super_pacgums: set[tuple[int, int]],
    ghosts: list[Ghost],
    points: int,
    duration: float
) -> bool:
    """Collect a Super Pac-Gum and make ghosts edible."""
    position = (player.x, player.y)

    if position not in super_pacgums:
        return False

    super_pacgums.remove(position)
    player.add_score(points)

    for ghost in ghosts:
        if not ghost.eaten:
            ghost.make_edible(duration)

    return True


def place_pacgums(
    maze: Grid,
    count: int,
    forbidden: set[tuple[int, int]],
    start_x: int,
    start_y: int,
    seed: int | None = None,
    candidates: set[tuple[int, int]] | None = None
) -> set[tuple[int, int]]:
    """Place Pac-Gums in reachable cells."""
    if candidates is None:
        candidates = reachable_cells(maze, start_x, start_y)

    positions = []
    for position in sorted(candidates):
        if position not in forbidden:
            positions.append(position)

    if count < 0 or count > len(positions):
        raise ValueError("Invalid Pac-Gum count")

    rng = random.Random(seed)
    return set(rng.sample(positions, count))
