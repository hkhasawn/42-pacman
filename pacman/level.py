import random
import sys
from dataclasses import dataclass

from pacman.config import GameConfig

from pacman.maze_provider import generate_maze

from pacman.ghost import Ghost
from pacman.maze import Maze
from pacman.pacgum import place_pacgums
from pacman.player import Player


@dataclass
class Level:
    """Own the generated maze, starting point, actors, and collectibles."""

    maze: Maze
    start: tuple[int, int]
    ghosts: list[Ghost]
    pacgums: set[tuple[int, int]]
    super_pacgums: set[tuple[int, int]]
    reachable: set[tuple[int, int]]


class LevelManager:
    """Manage game levels."""

    def __init__(self, total_levels: int) -> None:
        """Initialize level progression."""
        self.current_level = 0
        self.total_levels = total_levels
        self.remaining_time = 0.0
        self.paused = False
        self.current_maze: Maze | None = None

    def next_level(self) -> bool:
        """Move to the next level if available."""
        if self.current_level + 1 >= self.total_levels:
            return False

        self.current_level += 1
        return True

    def is_complete(
        self,
        pacgums: set[tuple[int, int]]
    ) -> bool:
        """Check whether all Pac-Gums are collected."""
        return len(pacgums) == 0

    def create_maze(
        self,
        config: GameConfig,
        seed_override: int | None = None,
    ) -> Maze:
        """Generate a maze for the current level."""
        level = config.level[self.current_level]
        # Increase maze dimensions with each level while respecting the
        # generator's supported maximum dimensions.
        width = min(level.width, 51)
        height = min(level.height, 41)

        if seed_override is not None:
            seed = seed_override
        elif self.current_level == 0:
            seed = config.seed
        else:
            seed = random.randint(1, 2**31 - 1)

        return generate_maze(width, height, seed)

    def setup_level(
        self,
        config: GameConfig,
        player: Player,
        seed_override: int | None = None,
    ) -> Level:
        """Construct a level without modifying the player."""
        maze = self.create_maze(config, seed_override)

        if not maze or not maze[0]:
            raise ValueError("Generated maze is empty")

        x, y = maze.center()
        reachable = maze.reachable_from(x, y)

        corners = maze.corners(reachable)

        if (x, y) in corners:
            raise ValueError("Player and ghost positions overlap")

        colors = [
            (255, 65, 80),
            (255, 150, 210),
            (50, 220, 255),
            (255, 165, 40),
        ]
        ghosts = [
            Ghost(ghost_x, ghost_y, colors[index])
            for index, (ghost_x, ghost_y) in enumerate(corners)
        ]

        super_pacgums = set(corners)

        forbidden = super_pacgums.copy()
        forbidden.add((x, y))

        available = reachable - forbidden
        gum_count = config.pacgum or len(available)
        if gum_count > len(available):
            print("Pac-Gum count exceeds available corridors; "
                  "filling available corridors", file=sys.stderr)
            gum_count = len(available)

        pacgums = place_pacgums(
            maze,
            gum_count,
            forbidden,
            x,
            y,
            seed=(
                config.seed
                if self.current_level == 0
                else None
            ),
            candidates=available
        )

        self.current_maze = maze
        self.start_timer(config.level_max_time)
        return Level(maze, (x, y), ghosts, pacgums, super_pacgums, reachable)

    def start_timer(self, max_time: int) -> None:
        """Start a new countdown for the configured level duration."""
        self.remaining_time = float(max_time)
        self.paused = False

    def tick(self, dt: float) -> None:
        """Advance the level timer only while gameplay is active."""
        if not self.paused:
            self.remaining_time = max(0.0, self.remaining_time - dt)

    def time_left(self) -> float:
        """Return remaining level time from the countdown."""
        return self.remaining_time

    def is_time_up(self) -> bool:
        """Check whether the level countdown reached zero."""
        return self.remaining_time <= 0.0

    def pause(self) -> None:
        """Suspend the timer until play resumes."""
        self.paused = True

    def resume(self) -> None:
        """Re-enable level timer updates."""
        self.paused = False

    def safe_setup_level(
        self,
        config: GameConfig,
        player: Player,
    ) -> Level | None:
        """Prepare a valid level with limited retries."""
        for attempt in range(10):
            seed_override = None

            if attempt > 0:
                seed_override = random.randint(1, 2**31 - 1)

            try:
                return self.setup_level(
                    config,
                    player,
                    seed_override,
                )
            except Exception as error:
                print(
                    f"Level generation attempt {attempt + 1}/10 failed: "
                    f"{error}", file=sys.stderr
                )

        return None
