@echo off
REM Shortcut to rebuild and collect static assets.
SET "SCRIPT_DIR=%~dp0"
CD "%SCRIPT_DIR%.."
REM TODO: Support other package managers. See TODO in refresh-static.sh
pnpm run build-css
python.exe .\manage.py collectstatic --no-input
