
"""Rendering utilities for the Pac-Man game."""

from __future__ import annotations

import pygame

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pacman.game import Game
from pacman.maze import Grid, Direction, has_wall


CELL = 32
HUD_HEIGHT = 70

DARK = (12, 12, 24)
WALL = (35, 80, 230)
YELLOW = (255, 220, 0)
WHITE = (245, 245, 245)


def draw_text(
    screen: pygame.Surface,
    font: pygame.font.Font,
    text: str,
    x: int,
    y: int,
    color: tuple[int, int, int] = WHITE,
    center: bool = False,
) -> None:
    """Draw text on the screen.

    Args:
        screen: The Pygame surface to draw on.
        font: Font used to render the text.
        text: Text to display.
        x: Horizontal position.
        y: Vertical position.
        color: RGB text color.
        center: Whether the position represents the center.
    """
    text_surface = font.render(text, True, color)
    rect = text_surface.get_rect()

    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)

    screen.blit(text_surface, rect)


def cell_center(x: int, y: int) -> tuple[int, int]:
    """Return the pixel center of a maze cell."""
    return (x * CELL + CELL // 2,
            HUD_HEIGHT + y * CELL + CELL // 2)


def draw_walls(screen: pygame.Surface, maze: Grid) -> None:
    """Draw four possible wall edges for each maze cell."""
    edges = (
        (Direction.UP.wall, (0, 0), (CELL, 0)),
        (Direction.RIGHT.wall, (CELL, 0), (CELL, CELL)),
        (Direction.DOWN.wall, (0, CELL), (CELL, CELL)),
        (Direction.LEFT.wall, (0, 0), (0, CELL)),
    )
    for y, row in enumerate(maze):
        for x, cell in enumerate(row):
            left, top = x * CELL, HUD_HEIGHT + y * CELL
            for bit, begin, end in edges:
                if has_wall(cell, bit):
                    pygame.draw.line(
                        screen, WALL,
                        (left + begin[0], top + begin[1]),
                        (left + end[0], top + end[1]), 3
                    )


def draw_collectibles(screen: pygame.Surface, game: Game) -> None:
    """Draw regular and power Pac-Gums at cell centers."""
    for x, y in game.pacgums:
        pygame.draw.circle(screen, WHITE, cell_center(x, y), 3)
    for x, y in game.super_pacgums:
        pygame.draw.circle(screen, (255, 180, 255),
                           cell_center(x, y), 7)


def draw_player(screen: pygame.Surface, game: Game) -> None:
    """Draw Pac-Man with its mouth facing the current movement direction."""
    center_x, center_y = cell_center(game.player.x, game.player.y)
    radius = CELL // 2 - 3
    pygame.draw.circle(screen, YELLOW, (center_x, center_y), radius)

    direction = game.player_direction
    if direction is None:
        # Face right before the player has started moving.
        direction = Direction.RIGHT

    mouth_half_height = int(radius * 0.48)
    # Direction vectors point from the center toward the mouth opening.
    vectors = {
        Direction.RIGHT: (1, 0),
        Direction.DOWN: (0, 1),
        Direction.LEFT: (-1, 0),
        Direction.UP: (0, -1),
    }
    dx, dy = vectors[direction]
    # Perpendicular vector gives the two corners of the mouth opening.
    px, py = -dy, dx
    tip = (center_x, center_y)
    mouth_center = (center_x + dx * (radius + 1),
                    center_y + dy * (radius + 1))
    mouth_top = (mouth_center[0] + px * mouth_half_height,
                 mouth_center[1] + py * mouth_half_height)
    mouth_bottom = (mouth_center[0] - px * mouth_half_height,
                    mouth_center[1] - py * mouth_half_height)
    pygame.draw.polygon(screen, DARK, [tip, mouth_top, mouth_bottom])


def draw_ghosts(screen: pygame.Surface, game: Game) -> None:
    """Draw each visible ghost, with eyes and edible state."""
    for ghost in game.ghosts:
        if ghost.eaten:
            continue
        color = ((60, 90, 255) if ghost.edible
                 else ghost.color)
        x, y = cell_center(ghost.x, ghost.y)
        pygame.draw.circle(screen, color, (x, y), CELL // 2 - 4)
        pygame.draw.circle(screen, WHITE, (x - 4, y - 2), 4)
        pygame.draw.circle(screen, WHITE, (x + 4, y - 2), 4)


def draw_maze(screen: pygame.Surface, game: Game) -> None:
    """Draw game maze, collectibles, player, and ghosts."""
    draw_walls(screen, game.maze)
    draw_collectibles(screen, game)
    draw_player(screen, game)
    draw_ghosts(screen, game)
