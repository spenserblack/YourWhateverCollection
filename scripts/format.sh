#!/bin/sh
# Formats and checks using all the formatters and style checkers for this project.
npm run format
pre-commit run --all-files
