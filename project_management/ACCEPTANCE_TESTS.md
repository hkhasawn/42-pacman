# Acceptance-test plan

This is a test plan, not a claim that the tests have passed. Run each case against the final checkout and record the real result, date, tester, and supporting evidence.

| ID | Feature / case | Procedure | Expected result | Recorded result |
| --- | --- | --- | --- | --- |
| AT-01 | Valid configuration | Run `python3 pac-man.py config.json` using the submitted configuration. | Game starts without a traceback and applies the configuration. | Not run / result not supplied |
| AT-02 | CLI argument count | Run with zero arguments and with two arguments. | Clear usage/error message; no traceback. | Not run / result not supplied |
| AT-03 | Missing configuration | Pass a path that does not exist. | Clear message and documented safe behavior; no traceback. | Not run / result not supplied |
| AT-04 | Invalid configuration | Test an empty file, malformed JSON, missing keys, invalid types/values, and lines beginning with `#`. | Invalid settings are handled safely and comment handling matches the subject. | Not run / result not supplied |
| AT-05 | Unknown configuration key | Add an unknown key to an otherwise valid config. | Unknown key is ignored. | Not run / result not supplied |
| AT-06 | Generator failure | Exercise the adapter's failure path without modifying the assigned package. | Failure is handled cleanly without an unhandled traceback. | Not run / result not supplied |
| AT-07 | Maze and walls | Move into walls and through junctions in all four directions. | Player cannot pass through walls and can navigate valid corridors. | Not run / result not supplied |
| AT-08 | Pac-Gums and scoring | Collect regular and Super-Pac-Gums. | Each item is collected once and adds the configured score. | Not run / result not supplied |
| AT-09 | Ghost behavior | Observe all four ghosts, chase behavior, powered/flee behavior, eaten state, and respawn. | Each ghost moves through corridors and exhibits the documented states. | Not run / result not supplied |
| AT-10 | Lives and respawn | Touch a non-edible ghost, then repeat until lives are exhausted. | A life is lost, Pac-Man respawns appropriately, and game-over occurs at zero lives. | Not run / result not supplied |
| AT-11 | Level progression and timer | Test gum completion, timer expiry, level transition, and completion of the final level. | Behavior matches the documented rules; score and remaining lives persist between levels. | Not run / result not supplied |
| AT-12 | Pause and resume | Pause during gameplay, wait, and resume. | Gameplay pauses and resumes correctly. | Not run / result not supplied |
| AT-13 | Cheat controls | Test `C`, `I`, `F`, `L`, `V`, and `K` separately. | Each key activates only its documented cheat behavior. | Not run / result not supplied |
| AT-14 | Highscore validation | Submit valid and invalid player names and scores. | Names are at most 10 characters and contain only alphanumeric characters/spaces; scores are non-negative integers; only the top ten are retained. | Not run / result not supplied |
| AT-15 | Highscore file errors | Test missing, malformed, and unwritable highscore files. | Errors are handled safely and the game does not crash. | Not run / result not supplied |
| AT-16 | Static checks | Run `make lint` and `make lint-strict` if those targets exist. | Commands complete and findings are resolved or documented. | Not run / attach actual output |
| AT-17 | Package build | Run `bash packaging/build.sh` if present and launch the produced binary. | Build succeeds and the packaged game starts on the target OS. | Not run / attach actual output |
| AT-18 | Platform download | Upload the intended free unlisted/private build, download it as a reviewer, and launch it. | The downloaded artifact launches and is playable. | Not run / add actual URL and test evidence |

## Previously reported issues to re-test

- Pac-Gums appeared sparse when the configuration specified `42`; the current configuration reportedly omits that override. Test the final configuration and record the observed result.
- Ghosts reportedly clustered or appeared to be fewer than four after movement updates. Verify all four in the running game.
- Queued turns reportedly felt unresponsive. Test turns at junctions in the actual UI.

## Result-recording standard

For each executed test, replace the recorded-result cell with the actual outcome, date, tester, and a reference to an issue, commit, or log where possible. If a test fails, record the observed behavior and defect; after a fix, rerun the same test and record the new result. Do not mark a test as passed based only on code inspection.
