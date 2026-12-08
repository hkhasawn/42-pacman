"""Small, independent screens for the Pac-Man Pygame interface."""

from __future__ import annotations

from enum import Enum
from typing import TYPE_CHECKING

import pygame

from pacman.highscore import (
    MAX_NAME_LENGTH, is_valid_name_char, load_highscores, save_highscore
)
from pacman.maze import Direction
from pacman.renderer import WHITE, draw_text

if TYPE_CHECKING:
    from pacman.ui import GameUI


class ScreenName(str, Enum):
    """Allow only the explicitly supported UI screen states."""

    MENU = "menu"
    SCORES = "scores"
    INSTRUCTIONS = "instructions"
    CONTROLS = "controls"
    PLAYING = "playing"
    PAUSED = "paused"
    END = "end"
    ERROR = "error"


KEY_DIRECTIONS: dict[int, Direction] = {
    pygame.K_UP: Direction.UP, pygame.K_w: Direction.UP,
    pygame.K_DOWN: Direction.DOWN, pygame.K_s: Direction.DOWN,
    pygame.K_LEFT: Direction.LEFT, pygame.K_a: Direction.LEFT,
    pygame.K_RIGHT: Direction.RIGHT, pygame.K_d: Direction.RIGHT,
}


class SelectableMenu:
    """Reused arrow-key menu component with wrap-around selection."""

    def __init__(self, labels: tuple[str, ...]) -> None:
        """Store choices and select the first one."""
        self.labels = labels
        self.selected = 0

    def move(self, step: int) -> None:
        """Change the current choice without leaving the menu bounds."""
        self.selected = (self.selected + step) % len(self.labels)

    def rows(self) -> list[str]:
        """Return rows with a marker before the selected choice."""
        return [
            ("> " if index == self.selected else "  ") + label
            for index, label in enumerate(self.labels)
        ]


class Screen:
    """Shared interface for input, timed updates and drawing."""

    def __init__(self, app: GameUI) -> None:
        """Store a reference to the application containing game state."""
        self.app = app

    def handle_event(self, event: pygame.event.Event) -> None:
        """Accept a keyboard event; screens may override."""

    def update(self, dt: float) -> None:
        """Accept a frame delta; screens may override."""

    def draw(self) -> None:
        """Draw the active screen; screens may override."""


class MenuScreen(Screen):
    """Start a game or open the three main-menu destinations."""

    def __init__(self, app: GameUI) -> None:
        """Construct the shared reusable menu widget."""
        super().__init__(app)
        self.menu = SelectableMenu((
            "Start Game", "Highscores", "Instructions", "Exit"
        ))

    def handle_event(self, event: pygame.event.Event) -> None:
        """Handle selection keys and the original one-key shortcuts."""
        key = event.key
        if key in (pygame.K_UP, pygame.K_w):
            self.menu.move(-1)
        elif key in (pygame.K_DOWN, pygame.K_s):
            self.menu.move(1)
        elif key in (pygame.K_RETURN, pygame.K_SPACE):
            self.select(self.menu.selected)
        elif key == pygame.K_h:
            self.select(1)
        elif key == pygame.K_i:
            self.select(2)
        elif key == pygame.K_ESCAPE:
            self.app.running = False

    def select(self, index: int) -> None:
        """Run exactly one action for the highlighted item."""
        if index == 0:
            self.app.begin_game()
        elif index == 1:
            self.app.scores = load_highscores(
                self.app.config.highscore_filename
            )
            self.app.screen_name = ScreenName.SCORES
        elif index == 2:
            self.app.screen_name = ScreenName.INSTRUCTIONS
        else:
            self.app.running = False

    def draw(self) -> None:
        """Draw the menu choices and top three high scores."""
        self.app.draw_background()
        self.app.show_lines("PAC-MAN", self.menu.rows() + [
            "UP/DOWN - Select    ENTER - Confirm"
        ])
        for index, record in enumerate(self.app.scores[:3]):
            draw_text(
                self.app.screen, self.app.small_font,
                f'{record["name"]}: {record["score"]}',
                self.app.width // 2, 400 + index * 30, WHITE, True
            )


class ScoresScreen(Screen):
    """Show ten saved scores with a route back to the menu."""

    def handle_event(self, event: pygame.event.Event) -> None:
        """Return to main menu when requested."""
        if event.key in (pygame.K_RETURN, pygame.K_ESCAPE):
            self.app.screen_name = ScreenName.MENU

    def draw(self) -> None:
        """Render all saved top-ten entries over the stadium background."""
        self.app.draw_background()
        lines = [
            f'{index + 1}. {entry["name"]} - {entry["score"]}'
            for index, entry in enumerate(self.app.scores[:10])
        ]
        self.app.show_lines("HIGHSCORES", lines + ["ESC - Back"])


class InstructionsScreen(Screen):
    """Explain player controls and review cheats."""

    def handle_event(self, event: pygame.event.Event) -> None:
        """Return from the instructions panel."""
        if event.key in (pygame.K_RETURN, pygame.K_ESCAPE):
            self.app.screen_name = ScreenName.MENU

    def draw(self) -> None:
        """Show the instructions and cheat-key legend over the stadium."""
        self.app.draw_background()
        self.app.show_lines("HOW TO PLAY", [
            "Arrows / WASD - Move", "Eat dots and avoid ghosts",
            "Power pellets make ghosts edible", "P / ESC - Pause",
            "C - Toggle cheat mode", "Cheat: I - Invincible",
            "F - Freeze ghosts", "L - Extra life",
            "K - Skip level", "V - Speed boost", "ESC - Back",
        ])


class ControlsScreen(Screen):
    """Show all in-game controls while keeping the current game paused."""

    def handle_event(self, event: pygame.event.Event) -> None:
        """Return to the game or quit to the main menu."""
        if event.key in (pygame.K_h, pygame.K_SLASH, pygame.K_ESCAPE,
                         pygame.K_RETURN, pygame.K_SPACE):
            if self.app.game is not None:
                self.app.game.resume()
                self.app.screen_name = ScreenName.PLAYING

    def draw(self) -> None:
        """Display movement, pause, and cheat controls."""
        self.app.draw_gameplay()
        self.app.show_lines("IN-GAME CONTROLS", [
            "ARROWS / W A S D - Move",
            "P / ESC - Pause the game",
            "H / ? - Show this controls menu",
            "C - Enable / disable cheat mode",
            "When cheat mode is ON:",
            "I - Toggle invincibility",
            "F - Freeze / unfreeze ghosts",
            "L - Add one life",
            "K - Skip the current level",
            "V - Toggle speed boost",
            "ENTER / SPACE / H / ESC - Return",
        ])


class PlayingScreen(Screen):
    """Convert held input to simulation updates and review actions."""

    def handle_event(self, event: pygame.event.Event) -> None:
        """Pause, show controls, move, or invoke a cheat action."""
        game = self.app.game
        if game is None:
            return
        key = event.key
        if key in (pygame.K_h, pygame.K_SLASH):
            game.pause()
            self.app.screen_name = ScreenName.CONTROLS
        elif key in (pygame.K_p, pygame.K_ESCAPE):
            game.pause()
            self.app.screen_name = ScreenName.PAUSED
        elif key in KEY_DIRECTIONS:
            game.request_direction(KEY_DIRECTIONS[key])
        elif key == pygame.K_c:
            game.toggle_cheat()
        elif game.cheat.enabled:
            if key == pygame.K_i:
                game.toggle_invincibility()
            elif key == pygame.K_f:
                game.toggle_ghost_freeze()
            elif key == pygame.K_l:
                game.add_life()
            elif key == pygame.K_v:
                game.toggle_speed_boost()
            elif key == pygame.K_k:
                game.skip_level()
        self.app.finish_game()

    def update(self, dt: float) -> None:
        """Advance held movement and game countdowns once per frame."""
        game = self.app.game
        if game is None:
            return
        game.update(dt)
        self.app.finish_game()

    def draw(self) -> None:
        """Draw the game and the always-visible heads-up display."""
        self.app.draw_gameplay()


class PausedScreen(Screen):
    """Show a two-choice pause menu without advancing simulation time."""

    def __init__(self, app: GameUI) -> None:
        """Reuse the exact menu component used on the start screen."""
        super().__init__(app)
        self.menu = SelectableMenu(("Resume", "Main Menu"))

    def handle_event(self, event: pygame.event.Event) -> None:
        """Resume or abandon the session according to the selection."""
        key = event.key
        if key in (pygame.K_UP, pygame.K_w):
            self.menu.move(-1)
        elif key in (pygame.K_DOWN, pygame.K_s):
            self.menu.move(1)
        elif key == pygame.K_p or (
            key == pygame.K_RETURN and self.menu.selected == 0
        ):
            if self.app.game is not None:
                self.app.game.resume()
            self.app.screen_name = ScreenName.PLAYING
        elif key == pygame.K_ESCAPE or (
            key == pygame.K_RETURN and self.menu.selected == 1
        ):
            self.app.game = None
            self.app.screen_name = ScreenName.MENU

    def draw(self) -> None:
        """Draw the frozen game and an accessible pause overlay."""
        self.app.draw_gameplay()
        self.app.show_lines("PAUSED", self.menu.rows() + [
            "UP/DOWN - Select    ENTER - Confirm"
        ])


class EndScreen(Screen):
    """Save a final score or return to the menu without saving."""

    def handle_event(self, event: pygame.event.Event) -> None:
        """Filter name characters and save only validated names."""
        key = event.key
        if key == pygame.K_ESCAPE:
            self.app.screen_name = ScreenName.MENU
        elif key == pygame.K_BACKSPACE:
            self.app.name_input = self.app.name_input[:-1]
        elif key == pygame.K_RETURN:
            if self.app.game is not None and save_highscore(
                self.app.config.highscore_filename,
                self.app.name_input, self.app.game.player.score
            ):
                self.app.scores = load_highscores(
                    self.app.config.highscore_filename
                )
                self.app.screen_name = ScreenName.MENU
        elif event.unicode and len(self.app.name_input) < MAX_NAME_LENGTH:
            if is_valid_name_char(event.unicode):
                self.app.name_input += event.unicode

    def draw(self) -> None:
        """Show name entry over the stadium background after the game ends."""
        self.app.draw_background()
        if self.app.game is None:
            return
        title = "YOU WIN!" if self.app.game.has_won() else "GAME OVER"
        self.app.show_lines(title, [
            f'Final score: {self.app.game.player.score}',
            "Enter your name (1-10 characters)",
            self.app.name_input + "_",
            "ENTER - Save score / ESC - Skip"
        ])


class ErrorScreen(Screen):
    """Gracefully report a level-generation error."""

    def handle_event(self, event: pygame.event.Event) -> None:
        """Return to the start menu after an error."""
        if event.key in (pygame.K_RETURN, pygame.K_ESCAPE):
            self.app.screen_name = ScreenName.MENU

    def draw(self) -> None:
        """Draw an error message over the stadium without a traceback."""
        self.app.draw_background()
        self.app.show_lines("ERROR", [
            "Unable to generate this level.", "ENTER - Main menu"
        ])
