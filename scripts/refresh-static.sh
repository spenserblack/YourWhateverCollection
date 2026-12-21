#!/bin/sh
# Shortcut to rebuild and collect static assets
SCRIPT_DIR="$(dirname "$(readlink -f "$0")")"
BASE_DIR="$(dirname "$SCRIPT_DIR")"
cd "$BASE_DIR"

npm run build-css
./manage.py collectstatic --no-input
