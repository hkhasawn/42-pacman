from typing import Any

from pacman.config import GameConfig

from pacman.cheat import CheatMode
from pacman.collision import check_all_collisions
from pacman.model import GameEvent, GameStatus
from pacman.ghost import Ghost, update_ghosts
from pacman.level import LevelManager
from pacman.maze import Direction, Maze
from pacman.pacgum import collect_pacgum, collect_super_pacgum
from pacman.player import Player


class Game:
    """Manage the Pac-Man game logic."""

    def __init__(self, config: dict[str, Any] | GameConfig) -> None:
        """Initialize game state."""
        if isinstance(config, GameConfig):
            self.config = config
        else:
            self.config = GameConfig.from_mapping(config)

        self.player = Player(
            x=0,
            y=0,
            lives=self.config.lives
        )

        self.level_manager = LevelManager(len(self.config.level))

        self.cheat = CheatMode()

        self.maze: Maze = Maze([[15]])
        self.ghosts: list[Ghost] = []
        self.reachable: set[tuple[int, int]] = set()
        self.player_direction: Direction | None = None
        self.queued_direction: Direction | None = None
        self.pacgums: set[tuple[int, int]] = set()
        self.super_pacgums: set[tuple[int, int]] = set()

        self.status = GameStatus.READY
        self.super_duration = float(self.config.super_duration)
        self.respawn_protection = (
            self.config.respawn_protection_ms / 1000.0
        )
        self.ghost_move_interval = (
            self.config.ghost_move_interval_ms / 1000.0
        )
        self.ghost_move_timer = 0.0
        self.player_move_timer = 0.0

    def is_frozen(self) -> bool:
        """Check whether the ghost freeze cheat is active."""
        return self.cheat.ghosts_frozen

    def load_level(self) -> bool:
        """Prepare the current level."""
        result = self.level_manager.safe_setup_level(
            self.config,
            self.player
        )

        if result is None:
            self.status = GameStatus.ERROR
            return False

        self.maze = result.maze
        self.ghosts = result.ghosts
        self.pacgums = result.pacgums
        self.super_pacgums = result.super_pacgums
        self.reachable = result.reachable
        self.player.set_start(*result.start)

        self.player_direction = None
        self.queued_direction = None
        self.status = GameStatus.PLAYING
        self.ghost_move_timer = 0.0
        self.player_move_timer = 0.0
        self.player.invulnerable_timer = 0.0
        return True

    def start(self) -> bool:
        """Start the first level."""
        if self.status != GameStatus.READY:
            return False

        return self.load_level()

    def move_player(self, direction: Direction | str) -> None:
        """Move Pac-Man and process the new position."""
        if self.status != GameStatus.PLAYING:
            return

        movement = Direction.parse(direction)
        if movement is None:
            return
        self.player_direction = movement
        self.queued_direction = None
        self.player_move_timer = 0.0
        self.move_player_step(movement)

    def request_direction(self, direction: Direction | str) -> None:
        """Queue a turn until Pac-Man reaches a corridor allowing it."""
        if self.status == GameStatus.PLAYING:
            self.queued_direction = Direction.parse(direction)

    def step_player(self) -> None:
        """Turn when possible, or keep travelling forward."""
        direction = self.queued_direction
        if direction is not None and self.maze.can_move(
            self.player.x, self.player.y, direction
        ):
            self.player_direction = direction
            self.queued_direction = None
        if self.player_direction is not None:
            self.move_player_step(self.player_direction)

    def move_player_step(self, direction: Direction) -> None:
        """Advance one legal cell and process collectibles and collisions."""
        if self.maze.can_move(self.player.x, self.player.y, direction):
            self.player.move(self.maze, direction)
        collect_pacgum(
            self.player, self.pacgums, self.config.points_per_pacgum
        )
        collect_super_pacgum(
            self.player, self.super_pacgums, self.ghosts,
            self.config.points_per_super_pacgum, self.super_duration
        )
        self.check_ghost_collisions()
        if self.status == GameStatus.PLAYING:
            self.check_level_completion()

    def update_ghost_timers(self, dt: float) -> None:
        """Tick ghost countdowns only outside freeze and pause."""
        if not self.is_frozen():
            for ghost in self.ghosts:
                ghost.update_respawn(dt)
                if not ghost.eaten:
                    ghost.update_edible(dt)

    def check_ghost_collisions(self) -> list[GameEvent]:
        """Process collisions with the four ghosts."""
        if self.status != GameStatus.PLAYING:
            return []

        events = check_all_collisions(
            self.player,
            self.ghosts,
            self.config.points_per_ghost,
            self.cheat,
            eaten_delay=self.config.ghost_eaten_delay_ms / 1000.0
        )

        if GameEvent.PLAYER_HIT in events:
            self.player_direction = None
            self.queued_direction = None
            self.player_move_timer = 0.0
            self.player.invulnerable_timer = self.respawn_protection

        if self.player.is_dead():
            self.status = GameStatus.GAME_OVER

        return events

    def advance_level(self) -> bool:
        """Advance and restore the index if setup fails."""
        previous = self.level_manager.current_level

        if not self.level_manager.next_level():
            self.status = GameStatus.WIN
            return True

        if self.load_level():
            return True

        self.level_manager.current_level = previous
        return False

    def check_level_completion(self) -> None:
        """Advance when all ordinary Pac-Gums are eaten."""
        if self.status != GameStatus.PLAYING:
            return

        if not self.level_manager.is_complete(self.pacgums):
            return

        self.advance_level()

    def handle_time_up(self) -> None:
        """Lose a life and restart the timed-out level."""
        if self.status != GameStatus.PLAYING:
            return

        self.player.lose_life()

        if self.player.is_dead():
            self.status = GameStatus.GAME_OVER
            return

        if not self.load_level():
            self.status = GameStatus.ERROR

    def update(
        self, dt: float = 0.0, held_direction: Direction | None = None
    ) -> list[GameEvent]:
        """Advance gameplay by a nonnegative time delta in seconds."""
        if self.status != GameStatus.PLAYING:
            return []
        if dt < 0:
            raise ValueError("dt must be nonnegative")

        if held_direction is not None:
            self.request_direction(held_direction)
        if (
            self.player_direction is not None
            or self.queued_direction is not None
        ):
            self.player_move_timer += dt
            move_interval = self.player_move_interval()
            if self.player_move_timer >= move_interval:
                self.player_move_timer %= move_interval
                self.step_player()
        else:
            self.player_move_timer = 0.0
        if self.status != GameStatus.PLAYING:
            return []

        self.level_manager.tick(dt)
        if self.level_manager.is_time_up():
            self.handle_time_up()
            return []

        self.player.update(dt)
        if not self.is_frozen():
            self.update_ghost_timers(dt)
            self.ghost_move_timer += dt
            if self.ghost_move_timer >= self.ghost_move_interval:
                update_ghosts(
                    self.ghosts, self.maze, self.player.x, self.player.y,
                    self.cheat, self.player_direction, self.reachable
                )
                self.ghost_move_timer %= self.ghost_move_interval

        events = self.check_ghost_collisions()
        if self.status == GameStatus.PLAYING:
            self.check_level_completion()
        return events

    def pause(self) -> None:
        """Pause game updates (no countdown advances while paused)."""
        if self.status == GameStatus.PLAYING:
            self.level_manager.pause()
            self.status = GameStatus.PAUSED

    def resume(self) -> None:
        """Resume game updates without shifting wall-clock deadlines."""
        if self.status == GameStatus.PAUSED:
            self.level_manager.resume()
            self.status = GameStatus.PLAYING

    def toggle_cheat(self) -> None:
        """Enable or disable review cheats."""
        self.cheat.toggle()

    def toggle_invincibility(self) -> None:
        """Toggle invincibility when the review mode is enabled."""
        if self.cheat.enabled:
            self.cheat.invincible = not self.cheat.invincible

    def toggle_ghost_freeze(self) -> None:
        """Toggle ghost freeze when the review mode is enabled."""
        if self.cheat.enabled:
            self.cheat.freeze_ghosts = not self.cheat.freeze_ghosts

    def toggle_speed_boost(self) -> None:
        """Toggle player speed boost when review mode is enabled."""
        if self.cheat.enabled:
            self.cheat.speed_boost = not self.cheat.speed_boost

    def player_move_interval(self) -> float:
        """Return the active player movement interval in seconds."""
        boosted = self.cheat.enabled and self.cheat.speed_boost
        interval_ms = (
            self.config.player_boost_interval_ms if boosted
            else self.config.player_move_interval_ms
        )
        return interval_ms / 1000.0

    def add_life(self) -> None:
        """Grant an extra life via the enabled review cheat."""
        if self.cheat.enabled and self.status == GameStatus.PLAYING:
            self.player.lives += 1

    def skip_level(self) -> bool:
        """Skip one level when the cheat allows it."""
        if self.status != GameStatus.PLAYING:
            return False

        if not self.cheat.can_skip_level():
            return False

        return self.advance_level()

    def time_left(self) -> float:
        """Return the remaining level time."""
        if self.status == GameStatus.READY:
            return float(self.config.level_max_time)

        if self.status == GameStatus.ERROR:
            return 0.0

        return self.level_manager.time_left()

    def get_level_number(self) -> int:
        """Return the displayed level number."""
        return self.level_manager.current_level + 1

    def is_game_over(self) -> bool:
        """Check whether the game has ended in defeat."""
        return self.status == GameStatus.GAME_OVER

    def has_won(self) -> bool:
        """Check whether all levels are completed."""
        return self.status == GameStatus.WIN
