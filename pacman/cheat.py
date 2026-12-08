class CheatMode:
    """Manage game cheat options."""

    def __init__(self) -> None:
        """Initialize cheat settings."""
        self.enabled = False
        self.invincible = False
        self.freeze_ghosts = False
        self.speed_boost = False

    @property
    def ghosts_frozen(self) -> bool:
        """Check whether the currently enabled cheat freezes ghosts."""
        return self.enabled and self.freeze_ghosts

    @property
    def is_invincible(self) -> bool:
        """Check whether the enabled cheat protects the player."""
        return self.enabled and self.invincible

    def can_skip_level(self) -> bool:
        """Return whether the skip cheat is active."""
        return self.enabled

    def toggle(self) -> None:
        """Toggle cheat mode and player invincibility."""
        self.enabled = not self.enabled
        self.invincible = self.enabled
        if self.enabled is False:
            self.freeze_ghosts = False
            self.speed_boost = False
