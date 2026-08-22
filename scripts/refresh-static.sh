#!/bin/sh
# Shortcut to rebuild and collect static assets
SCRIPT_DIR="$(dirname "$(readlink -f "$0")")"
BASE_DIR="$(dirname "$SCRIPT_DIR")"
cd "$BASE_DIR"
# TODO: Support other package managers. Can be done by checking for the presence of the
#				executable, or by checking for the presence of the lock file.
pnpm run build-css
./manage.py collectstatic --no-input
