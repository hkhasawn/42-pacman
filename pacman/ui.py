"""Application shell that delegates Pygame input and drawing to screens."""

import math
import os
from typing import Any

import pygame

from pacman.config import GameConfig
from pacman.game import Game
from pacman.highscore import load_highscores
from pacman.renderer import (
    CELL, HUD_HEIGHT, DARK, WHITE, draw_maze, draw_text
)
from pacman.screens import (
    ControlsScreen, EndScreen, ErrorScreen, InstructionsScreen, MenuScreen,
    PausedScreen, PlayingScreen, ScoresScreen, Screen, ScreenName
)


class GameUI:
    """Create a window and run one active screen at a time."""

    def __init__(self, config: dict[str, Any]) -> None:
        """Build the window and all reusable screen controllers."""
        self.config = GameConfig.from_mapping(config)
        pygame.init()
        # Reserve enough room for the largest progressively sized maze.
        max_width = max(
            min(level.width, 51)
            for index, level in enumerate(self.config.level)
        )
        max_height = max(
            min(level.height, 41)
            for index, level in enumerate(self.config.level)
        )
        self.width = max(self.config.window_width, max_width * CELL + 280)
        self.height = max(
            self.config.window_height, max_height * CELL + HUD_HEIGHT
        )
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("Pac-Man | 42")
        # Load the bundled Spotify Camp Nou 4K background for menus and gameplay.
        background_file = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            "assets", "spotify_camp_nou_4k.png"
        )
        self.background_image = pygame.image.load(background_file).convert()
        self.small_font = pygame.font.Font(None, 25)
        self.title_font = pygame.font.Font(None, 65)
        self.clock = pygame.time.Clock()
        self.game: Game | None = None
        self.scores = load_highscores(self.config.highscore_filename)
        self.screen_name = ScreenName.MENU
        self.name_input = ""
        self.running = True
        self.screens: dict[ScreenName, Screen] = {
            ScreenName.MENU: MenuScreen(self),
            ScreenName.SCORES: ScoresScreen(self),
            ScreenName.INSTRUCTIONS: InstructionsScreen(self),
            ScreenName.CONTROLS: ControlsScreen(self),
            ScreenName.PLAYING: PlayingScreen(self),
            ScreenName.PAUSED: PausedScreen(self),
            ScreenName.END: EndScreen(self),
            ScreenName.ERROR: ErrorScreen(self),
        }

    def begin_game(self) -> None:
        """Create a fresh engine and show the initial level or error."""
        self.game = Game(self.config)
        self.screen_name = (
            ScreenName.PLAYING if self.game.start() else ScreenName.ERROR
        )

    def finish_game(self) -> None:
        """Select an end or error screen when gameplay has finished."""
        if self.game is None:
            return
        if self.game.status in ("win", "game_over"):
            self.name_input = ""
            self.screen_name = ScreenName.END
        elif self.game.status == "error":
            self.screen_name = ScreenName.ERROR

    def draw_background(self) -> None:
        """Scale and draw the bundled stadium image to fill the window."""
        background = pygame.transform.smoothscale(
            self.background_image, (self.width, self.height)
        )
        self.screen.blit(background, (0, 0))

    def show_lines(self, title: str, lines: list[str]) -> None:
        """Draw centered text lines shared by all menus."""
        center_x = self.width // 2
        draw_text(
            self.screen, self.title_font, title, center_x, 92,
            (255, 220, 0), True
        )
        for index, line in enumerate(lines):
            draw_text(
                self.screen, self.small_font, line,
                center_x, 185 + index * 36, WHITE, True
            )

    def draw_gameplay(self) -> None:
        """Draw the game board and mandatory score/lives/level/time HUD."""
        game = self.game
        if game is None:
            return
        self.draw_background()
        draw_maze(self.screen, game)
        draw_text(
            self.screen, self.small_font,
            f'Score: {game.player.score}  '
            f'Lives: {game.player.lives}  '
            f'Level: {game.get_level_number()}  '
            f'Time: {math.ceil(game.time_left())}',
            10, 12
        )
        if game.cheat.enabled:
            draw_text(
                self.screen, self.small_font,
                "CHEAT ON", 12, 40, (255, 180, 60)
            )
        # Keep the control legend visible beside the maze during gameplay.
        panel_x = max(game.maze[0].__len__() * CELL + 24, self.width - 250)
        pygame.draw.line(
            self.screen, (70, 75, 110),
            (panel_x - 14, 76), (panel_x - 14, self.height - 24), 2
        )
        draw_text(
            self.screen, self.small_font, "CONTROLS", panel_x, 88,
            (255, 220, 0)
        )
        control_lines = [
            ("MOVE", "Arrows / WASD"),
            ("PAUSE", "P / ESC"),
            ("CHEAT MODE", "C"),
            ("INVINCIBLE*", "I"),
            ("FREEZE GHOSTS*", "F"),
            ("EXTRA LIFE*", "L"),
            ("SKIP LEVEL*", "K"),
            ("SPEED BOOST*", "V"),
        ]
        for index, (action, keys) in enumerate(control_lines):
            y = 130 + index * 43
            draw_text(
                self.screen, self.small_font, action, panel_x, y,
                (180, 190, 230)
            )
            draw_text(
                self.screen, self.small_font, keys, panel_x, y + 20, WHITE
            )
        draw_text(
            self.screen, self.small_font, "* Cheat mode required",
            panel_x, 130 + len(control_lines) * 43, (255, 180, 60)
        )

    def run(self) -> None:
        """Dispatch input and time deltas to the currently active screen."""
        while self.running:
            dt = self.clock.tick(60) / 1000.0
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.KEYDOWN:
                    self.screens[self.screen_name].handle_event(event)
            self.screens[self.screen_name].update(dt)
            self.screen.fill(DARK)
            self.screens[self.screen_name].draw()
            pygame.display.flip()
        pygame.quit()
