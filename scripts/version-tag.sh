#!/bin/sh
# Generates a tag from the contents of the VERSION file.
SCRIPT_DIR="$(dirname "$(readlink -f "$0")")"
BASE_DIR="$(dirname "$SCRIPT_DIR")"
cd "$BASE_DIR"
VERSION="$(head -1 VERSION)"
git tag "v$VERSION" -m "$VERSION"
echo "Created tag v$VERSION"
