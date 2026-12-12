#!/bin/sh
# Shortcut to rebuild and collect static assets
SCRIPT_DIR="$(dirname "$(readlink -f "$0")")"
BASE_DIR="$(dirname "$SCRIPT_DIR")"
cd "$BASE_DIR"

# NOTE: npm will fail with an error because the package manager is pnpm, but at least
#				that error message will explain that pnpm is required.
if command -v pnpm >/dev/null 2>&1
then
	pnpm run build-css
else
	npm run build-css
fi

./manage.py collectstatic --no-input
