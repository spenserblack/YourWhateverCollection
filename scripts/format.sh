#!/bin/sh
# Formats and checks using all the formatters and style checkers for this project.
# TODO: Support other package managers. Can be done by checking for the presence of the
#				executable, or by checking for the presence of the lock file.
pnpm format
pre-commit run --all-files
