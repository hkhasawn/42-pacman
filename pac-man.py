"""Launch Pac-Man using a JSON configuration file."""

import os
from pathlib import Path
import sys

from pacman.config import load_config


def config_path() -> str | None:
    """Require one JSON argument for source; use bundled config if frozen."""
    if len(sys.argv) == 2 and sys.argv[1].lower().endswith(".json"):
        return sys.argv[1]
    if len(sys.argv) == 1 and getattr(sys, "frozen", False):
        return str(Path(sys.executable).with_name("config.json"))
    return None


def main() -> int:
    """Validate launch arguments and exit without a traceback on error."""
    filename = config_path()
    if filename is None:
        print("Usage: python3 pac-man.py config.json", file=sys.stderr)
        return 1
    try:
        if getattr(sys, "frozen", False):
            os.chdir(Path(sys.executable).parent)
        config = load_config(filename)
        from pacman.ui import GameUI
        GameUI(config).run()
    except KeyboardInterrupt:
        return 130
    except Exception as error:
        print(f"Could not run the game: {error}", file=sys.stderr)
        return 1
    finally:
        try:
            import pygame
            pygame.quit()
        except ImportError:
            pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
