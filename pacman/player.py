from pacman.entity import Entity


class Player(Entity):
    """Represent the Pac-Man player."""

    def __init__(
        self, x: int, y: int, lives: int = 3
    ) -> None:
        """Initialize the player's position and state."""
        super().__init__(x, y)
        self.lives = lives
        self.score = 0
        self.invulnerable_timer = 0.0

    @property
    def is_invulnerable(self) -> bool:
        """Whether a normal collision currently ignores the player."""
        return self.invulnerable_timer > 0.0

    def update(self, dt: float) -> None:
        """Reduce respawn protection only during active gameplay."""
        self.invulnerable_timer = max(0.0, self.invulnerable_timer - dt)

    def lose_life(self) -> None:
        """Decrease the player's lives without going below zero."""
        if self.lives > 0:
            self.lives -= 1

    def is_dead(self) -> bool:
        """Check whether the player has no lives left."""
        return self.lives == 0

    def add_score(self, points: int) -> None:
        """Add positive points to the player's score."""
        if points >= 0:
            self.score += points
