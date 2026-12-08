import random

from pacman.entity import Entity
from pacman.cheat import CheatMode
from pacman.maze import Direction, Grid, can_move


class Ghost(Entity):
    """Represent a ghost that moves randomly through the maze."""

    def __init__(
        self,
        x: int,
        y: int,
        color: tuple[int, int, int] = (255, 65, 80)
    ) -> None:
        """Initialize the ghost position and state."""
        super().__init__(x, y)
        self.color = color
        self.edible = False
        self.edible_timer = 0.0
        self.eaten = False
        self.respawn_timer = 0.0
        self.last_direction: Direction | None = None

    def move(self, maze: Grid, direction: Direction | str) -> None:
        """Move the ghost one cell in a legal direction."""
        old_position = (self.x, self.y)
        super().move(maze, direction)
        if (self.x, self.y) != old_position:
            self.last_direction = Direction.parse(direction)

    def get_valid_directions(self, maze: Grid) -> list[Direction]:
        """Return directions that are not blocked by walls."""
        return [
            direction for direction in Direction
            if can_move(maze, self.x, self.y, direction)
        ]

    def choose_direction(
        self,
        maze: Grid,
        player_x: int = 0,
        player_y: int = 0,
        fleeing: bool = False,
        distances: dict[tuple[int, int], int] | None = None,
        occupied: set[tuple[int, int]] | None = None
    ) -> Direction | None:
        """Choose a random legal step, avoiding reversals when possible."""
        directions = self.get_valid_directions(maze)
        if not directions:
            return None

        # Avoid walking straight back unless it is the only legal option.
        if self.last_direction is not None and len(directions) > 1:
            forward_options = [
                direction for direction in directions
                if direction != self.last_direction.opposite
            ]
            if forward_options:
                directions = forward_options

        # Prefer unoccupied cells so ghosts are less likely to pile up.
        if occupied:
            unoccupied_options = [
                direction for direction in directions
                if (
                    self.x + direction.dx,
                    self.y + direction.dy
                ) not in occupied
            ]
            if unoccupied_options:
                directions = unoccupied_options

        return random.choice(directions)

    def update(
        self,
        maze: Grid,
        player_x: int,
        player_y: int,
        distances: dict[tuple[int, int], int] | None = None,
        occupied: set[tuple[int, int]] | None = None
    ) -> None:
        """Move a live ghost randomly; timers are managed by the game loop."""
        if self.eaten:
            return
        direction = self.choose_direction(
            maze, player_x, player_y, self.edible, distances, occupied
        )
        if direction is not None:
            self.move(maze, direction)

    def make_edible(self, duration: float) -> None:
        """Set the countdown for the ghost's edible state."""
        self.edible_timer = max(0.0, duration)
        self.edible = self.edible_timer > 0.0

    def update_edible(self, dt: float = 0.0) -> None:
        """Expire edible mode after active, unfrozen simulation time."""
        if self.edible:
            self.edible_timer = max(0.0, self.edible_timer - dt)
            if self.edible_timer == 0.0:
                self.edible = False

    def get_eaten(self, delay: float = 3.0) -> bool:
        """Mark an edible ghost as eaten until its respawn countdown ends."""
        if not self.edible or self.eaten:
            return False
        self.eaten = True
        self.edible = False
        self.edible_timer = 0.0
        self.respawn_timer = max(0.0, delay)
        return True

    def update_respawn(self, dt: float = 0.0) -> None:
        """Return an eaten ghost to its starting corner when time expires."""
        if self.eaten:
            self.respawn_timer = max(0.0, self.respawn_timer - dt)
            if self.respawn_timer == 0.0:
                self.x = self.start_x
                self.y = self.start_y
                self.eaten = False
                self.last_direction = None


def update_ghosts(
    ghosts: list[Ghost],
    maze: Grid,
    player_x: int,
    player_y: int,
    cheat: CheatMode,
    player_direction: Direction | str | None = None,
    reachable: set[tuple[int, int]] | None = None
) -> None:
    """Move each active ghost randomly, unless the freeze cheat is enabled."""
    if cheat.ghosts_frozen:
        return

    occupied = {
        (ghost.x, ghost.y) for ghost in ghosts if not ghost.eaten
    }
    for ghost in ghosts:
        if ghost.eaten:
            continue
        occupied.discard((ghost.x, ghost.y))
        ghost.update(maze, player_x, player_y, occupied=occupied)
        occupied.add((ghost.x, ghost.y))
