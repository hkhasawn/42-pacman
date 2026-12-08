#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -m PyInstaller --noconfirm --clean pacman42.spec
cp config.json dist/pacman42/config.json
cp README.txt dist/pacman42/README.txt
printf 'Build: dist/pacman42/ (launch dist/pacman42/pacman42)\n'
printf 'Test the executable on the target OS before uploading to itch.io.\n'
