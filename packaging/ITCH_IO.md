# Publishing a free, unlisted Pac-Man build on itch.io

This project has **not** been uploaded by this script. Publishing requires
access to the team's itch.io account and a tested build for each target OS.

## Build and smoke test (Linux)

```bash
make install
python3 -m pip install pyinstaller
bash packaging/build.sh
./dist/pacman42/pacman42
```

The generated **folder** `dist/pacman42/` includes the executable, its
support files, `config.json` and `README.txt`. Keep the folder intact.
Test menus, collisions, victory/defeat, name entry, and score persistence.
Build on the target operating system; a Linux executable will not run on Windows.

## Publish

1. Create a free itch.io project, choose **unlisted/restricted visibility**
   using the site's current project settings, and provide suitable screenshots.
2. Install the official itch.io `butler` client and sign in:
   `butler login`.
3. Push the folder (replace both placeholders):
   `butler push dist/pacman42/ USERNAME/GAME:linux`
4. Install/download the uploaded build via the platform and launch it.
5. Record the build version, platform URL, date and results in
   `project_management/ACCEPTANCE_TESTS.md`.

**Do not report deployment as complete until the team has uploaded and
successfully downloaded/tested the build.**
