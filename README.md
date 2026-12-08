*This activity has been created as part of the 42 curriculum by hkhasawn, kkharfan.*

# Pac-Man

## Description

A Python remake of Pac-Man for the 42 curriculum. Move through generated
mazes, collect Pac-Gums, avoid four autonomous ghosts and clear ten or more
levels before losing all lives or running out of time.

## Instructions

Requires Python 3.10+ and the assigned external A-Maze-ing wheel.

```bash
make install
python3 pac-man.py config.json
```

The program accepts **exactly one configuration-file argument** when run
from Python source. `make run` uses `config.json`. `make debug` runs pdb;
`make lint` and `make lint-strict` check style and types; `make clean`
removes Python caches.

Main menu: Up/Down and Enter (Start, Highscores, Instructions, Exit).
During play: arrows or WASD, with automatic continued movement and queued
turns. Pause/resume: P or Escape. Follow on-screen menu instructions.

Cheat mode: toggle with C during play; once enabled: I = invincibility,
F = freeze ghosts, L = extra life, V = speed boost, K = skip level.

The packaging instructions are in [packaging/ITCH_IO.md](packaging/ITCH_IO.md).
A packaged executable reads `config.json` from beside the executable.

## Resources

- [Python documentation](https://docs.python.org/3/)
- [Pygame documentation](https://www.pygame.org/docs/)
- [42 project subject](en.subject.pdf) (provided separately; not in this archive)
- The assigned A-Maze-ing wheel supplied by another group.

**AI assistance:** ChatGPT was used to assist with code review, Python
refactoring suggestions, troubleshooting ghost movement and controls,
explaining type hints, drafting documentation, and packaging preparation.
All generated changes require team review, testing and peer verification.
Replace or extend this statement to match your team's actual use.

## Configuration

The configuration file is JSON, with support for whole-line `#` comments,
`//` and `/* ... */` comments and trailing comments. Unknown keys are
ignored; invalid values are replaced by safe defaults with a warning.

| Key | Default | Meaning |
| --- | --- | --- |
| `highscore_filename` | `highscores.json` | Local scoreboard file |
| `level` | Ten `21 x 15` levels | Array of `{ "width": ..., "height": ... }` |
| `lives` | `3` | Initial number of lives |
| `points_per_pacgum` | `10` | Regular Pac-Gum score |
| `points_per_super_pacgum` | `50` | Super Pac-Gum score |
| `points_per_ghost` | `200` | Edible ghost score |
| `seed` | `42` | First-level generation seed |
| `level_max_time` | `90` | Seconds available per level |
| `pacgum` | automatic (optional) | Nonzero overrides regular-gum count |
| `super_duration` | `5` | Power-up duration, seconds |
| `ghost_move_interval_ms` | `300` | Ghost step interval, milliseconds |
| `respawn_protection_ms` | `1500` | Post-hit protection, milliseconds |
| `ghost_eaten_delay_ms` | `3000` | Eaten ghost respawn delay |
| `window_width` | `680` | Window width in pixels |
| `window_height` | `610` | Window height in pixels |
| `player_move_interval_ms` | `140` | Regular player step delay |
| `player_boost_interval_ms` | `70` | Boosted player step delay |

Example:

```json
{
  "lives": 3,
  "seed": 42,
  "level_max_time": 90,
  "level": [{"width": 21, "height": 15}]
}
```

A level list shorter than ten is padded with safe default levels.

## Highscore

The game stores the top ten nonnegative integer scores in a JSON file.
Names are limited to ten characters, with letters, numbers and spaces.
Scores are loaded for the main menu and saved after game completion; the
implementation handles missing or invalid score files gracefully.

## Maze Generation

`pacman/maze_provider.py` adapts the assigned `mazegenerator` package.
The original wheel is not modified. Maze generation uses `perfect=False`,
a fixed seed for the first level and randomized subsequent levels.
The adapter passes the generated corridors to the game maze model.

## Implementation

Pygame handles input and rendering. The game engine owns progression,
movement, collision rules and `dt` timers. Ghosts chase or flee using
corridor-aware pathfinding. Super Pac-Gums temporarily make ghosts edible;
cheat keys help a reviewer test special cases.

## General Software Architecture

```text
pac-man.py -> pacman/config.py -> pacman/ui.py
                                     |
                                 pacman/screens.py
                                     |
                                 pacman/game.py
                                  /        \
                     pacman/level.py   pacman/ghost.py
                            |             |
                     pacman/maze.py   pacman/entity.py
                            |
                    pacman/maze_provider.py -> mazegenerator (external)
```

`pacman/renderer.py` draws the state produced by the game. Highscores are
managed in `pacman/highscore.py`. The package keeps UI and game rules
in separate modules.

## Project Management

See [project_management/](project_management/) for project decisions,
risks, timeline, team tasks and acceptance checks. Team-specific dates,
commit references and identities must be completed from the real Git log.

**Before submitting:** replace `hkhasawn, kkharfan` with actual 42 logins
and review the AI-assistance statement. No team history was invented.


### Progressive Maze Size

Maze dimensions increase as the player advances. Each level is explicitly configured with dimensions that increase by 1 column
and 1 row from the previous level, capped at 51 columns
and 41 rows to stay within the maze generator's supported limits. The game
window reserves space for the largest configured level and the controls panel.
