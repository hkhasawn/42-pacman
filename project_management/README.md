# Project management

This directory documents how the Pacman activity is planned, tracked, reviewed, and prepared for submission. It contains the project timeline, team organisation, engineering decisions, risk register, acceptance-test plan, and open blockers.

## Project approach

The activity is managed around six workstreams:

1. **Requirements and architecture:** translate the 42 subject into implementation requirements and define module responsibilities.
2. **Core game:** implement the game loop, player movement, maze collision, scoring, lives, and level progression.
3. **Maze and enemies:** integrate the assigned external A-Maze-ing package and implement ghost behavior.
4. **Interface and persistence:** implement menus, HUD, pause/resume, cheat controls, and persistent highscores.
5. **Quality assurance:** test configuration errors, gameplay behavior, highscore edge cases, and static checks.
6. **Packaging and submission:** build the distribution, test it on the target operating system, and verify the uploaded build can be downloaded and launched.

## Evidence and reporting rules

Project-management documentation is useful only when it reflects actual work. Dates, usernames, task ownership, commit hashes, test results, staff decisions, and platform URLs must come from real records. The documents distinguish implementation reported in the project notes from behavior that has been independently tested. No test is considered passed until it has been executed and its result recorded.

## Documents

- [Timeline and progress](TIMELINE.md)
- [Team organisation](TEAM.md)
- [Engineering decisions](DECISIONS.md)
- [Risks and mitigation](RISKS.md)
- [Acceptance-test plan](ACCEPTANCE_TESTS.md)
- [Open blockers and submission gate](BLOCKERS.md)
