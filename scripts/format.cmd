@echo off
REM Formats and checks using all the formatters and style checkers for this project.
REM TODO: Support other package managers. See TODO in format.sh
pnpm run format
pre-commit.exe run --all-files
