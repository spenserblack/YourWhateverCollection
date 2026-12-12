#!/bin/sh
# Formats and checks using all the formatters and style checkers for this project.

# NOTE: npm will fail with an error because the package manager is pnpm, but at least
#				that error message will explain that pnpm is required.
if command -v pnpm >/dev/null 2>&1
then
	pnpm format
else
	npm run format
fi

pre-commit run --all-files
