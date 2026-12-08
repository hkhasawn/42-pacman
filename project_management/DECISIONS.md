# Engineering decisions

This record captures the technical choices described in the project notes. Confirm file paths and implementation details against the final repository before submission.

| Decision | Rationale and trade-off | Code reference recorded in project notes | Verification |
| --- | --- | --- | --- |
| Python with Pygame | Supports an interactive event loop, keyboard input, and graphical rendering. Compliance depends on the subject's restriction that each graphics-library function used must have an MLX equivalent. | `pacman/ui.py` | Review actual API calls and obtain staff confirmation if needed. |
| Use the assigned external maze generator | The subject explicitly requires an external A-Maze-ing package and prohibits writing a replacement generator. The adapter must accommodate the package interface without modifying the package. | `pacman/maze_provider.py` | Install and test the exact assigned package/wheel. |
| JSON configuration with safe fallbacks | Allows settings to be changed for the defense while allowing missing or invalid values to be handled without a crash. Unknown keys should be ignored. | `pacman/config.py` | Test comments, malformed JSON, missing keys, invalid values, and unknown keys. |
| Four ghosts with corridor-based movement | Supports the required Pac-Man gameplay and allows enemies to move through the maze corridors. | `pacman/ghost.py`, `pacman/game.py` | Verify all four ghosts and their behaviors in rendered gameplay. |
| Local JSON highscore table | Provides persistent storage without requiring a separate service. The subject requires a top-ten table with validated names and scores. | `pacman/highscore.py` | Test loading, saving, validation, corruption, and file-access errors. |
| PyInstaller one-folder package | Bundles application dependencies in a distributable folder and can keep configuration editable where the packaging layout permits. | `pacman42.spec` | Build on the target operating system and launch the resulting artifact. |

## Graphics-library compliance

The subject states that a graphical library is considered similar to MLX only if each function used has an equivalent in MLX; a function without an equivalent is not allowed. Therefore, Pygame use must not be treated as automatically approved.

Review the actual Pygame calls used by the application, compare them with the permitted MLX functionality, and record the result of the technical review or the staff decision. No staff approval was included in the supplied project records.

## Maze-generator integration

The generator is external and assigned by the activity. Keep the supplied package unmodified. The adapter should absorb differences in the package interface, request Pac-Man-compatible corridors using `PERFECT = False` as specified by the subject, and handle generation errors cleanly.

## Additional decision record

For any new significant decision, record the date, decision, alternatives considered, rationale and trade-offs, participants, and supporting commit/issue/meeting record.
