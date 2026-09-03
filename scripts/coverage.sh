#!/bin/sh
# Shortcut to run tests with coverage.
SCRIPT_DIR="$(dirname "$(readlink -f "$0")")"
BASE_DIR="$(dirname "$SCRIPT_DIR")"
cd "$BASE_DIR"
coverage run ./manage.py test
coverage report
