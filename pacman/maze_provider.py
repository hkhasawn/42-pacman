"""Adapter for the assigned, unmodified A-Maze-ing wheel."""

from typing import cast

from mazegenerator import MazeGenerator

from pacman.maze import Maze


class MazeGenerationError(Exception):
    """Represent a failure caused by the external maze generator."""


def generate_maze(width: int, height: int, seed: int) -> Maze:
    """Run the external generator with imperfect corridors, safely."""
    try:
        generator = MazeGenerator(
            size=(width, height), perfect=False, seed=seed
        )
        cells = cast(list[list[int]], generator.maze)
        return Maze(cells)
    except Exception as error:
        raise MazeGenerationError(str(error)) from error
