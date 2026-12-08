# Risks and mitigation

| Risk | Impact | Mitigation | Status |
| --- | --- | --- | --- |
| Pygame APIs may not satisfy the MLX-equivalence rule | High — possible subject-compliance failure | Review every used graphics API and obtain staff confirmation where required. | Open: no decision/equivalence evidence supplied |
| Assigned maze generator fails or changes interface | High — maze generation may fail during peer review | Keep an adapter, handle exceptions cleanly, and test the exact assigned package without modifying it. | Open until the assigned package is tested |
| Missing or invalid reviewer configuration | High — startup failure or incorrect settings | Validate values, use documented safe defaults, ignore unknown keys, and test malformed inputs. | Open until configuration tests have recorded results |
| Packaged binary fails on the target operating system | High — distribution requirement not met | Build and launch the packaged game on the target OS, then play through representative scenarios. | Open: no build/launch evidence supplied |
| Highscore file is missing, corrupt, or unwritable | Medium — scores may be lost or the application may crash | Validate loaded data, handle I/O errors, and test missing/corrupt/unwritable cases. | Open until highscore tests have recorded results |
| Project-management evidence is incomplete | High — the project process may not be adequately demonstrated | Reconstruct the timeline and responsibilities from actual Git history and team records. | Open: actual dates and ownership are not supplied |
| Platform upload or fresh download fails | High — deployment requirement not met | Upload the intended build and test a fresh download and launch. | Open: URL and test evidence not supplied |
| README differs from the actual source | High — reviewers may be unable to run the project or may be misled about its features | Cross-check all commands, defaults, controls, module paths, and feature claims against the final checkout. | Must be checked before submission |

## Risk review procedure

Review the risk register before submission and after significant changes. Update a status only when the mitigation has been performed and supporting evidence is available. A proposed mitigation is not proof that the risk has been resolved.
