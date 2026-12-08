"""Common grid position and movement for game actors."""

from pacman.maze import Direction, Grid, move_player


class Entity:
    """A movable actor with a fixed respawn position."""

    def __init__(self, x: int, y: int) -> None:
        """Remember the actor's current and starting cell."""
        self.x = x
        self.y = y
        self.start_x = x
        self.start_y = y

    def move(self, maze: Grid, direction: Direction | str) -> None:
        """Move a single legal cell, or remain if blocked."""
        self.x, self.y = move_player(maze, self.x, self.y, direction)

    def respawn(self) -> None:
        """Return to the actor's starting cell."""
        self.x = self.start_x
        self.y = self.start_y

    def set_start(self, x: int, y: int) -> None:
        """Store a new spawn and move the actor there."""
        self.start_x, self.start_y = x, y
        self.respawn()
