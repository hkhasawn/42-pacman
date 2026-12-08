# Open blockers and submission gate

These items remain open because the supplied records do not include evidence that they have been resolved.

| Blocker | Required action | Evidence needed to close it | Status |
| --- | --- | --- | --- |
| Team identity and task ownership | Enter the actual 42 login(s) and document each person's real contributions | Confirmed roster and commit/issue/review evidence | Open |
| README first-line requirement | Replace the username placeholder with the exact required italicised 42 curriculum statement | Root `README.md` | Open |
| Timeline evidence | Reconstruct actual milestone dates from Git history and team records | Dated commits, issues, or authentic notes | Open |
| Pygame / MLX compliance | Review the used graphics functions and obtain staff confirmation if necessary | Function-by-function review or written staff decision | Open |
| Assigned maze package | Install and test the assigned package in the expected Linux review environment without modifying it | Installation/run output and test record | Open |
| Acceptance testing | Execute the test plan and record real outcomes | Date, tester, result, and supporting issue/commit/log for each test | Open |
| Static analysis | Run the required lint commands and resolve or document failures | Actual command output | Open |
| Target-platform package | Build and test the package on the target OS | Build log and successful launch/gameplay record | Open |
| itch.io or equivalent release | Upload the free unlisted/private build and test a fresh download | Actual project URL and download/launch test record | Open |
| README accuracy | Verify configuration, controls, commands, architecture paths, and feature claims against the final source | Final source review | Open |

## Submission gate

Before submitting, confirm that:

- The root README is in English and its first line contains the actual 42 login(s).
- The required Makefile rules are present and work.
- Configuration errors are handled without an unhandled traceback.
- The assigned A-Maze-ing package is used as-is and the adapter handles its interface.
- Highscores validate names and scores, retain the top ten, and handle file errors.
- The gameplay and cheat controls have been tested.
- The graphics-library compliance concern has been reviewed.
- The packaged game has been built and tested on the target platform.
- The project-management documents contain authentic dates, responsibilities, and evidence.
- Every test result and deployment claim matches what was actually observed.

Do not mark a blocker closed until its evidence exists.
