@echo off
REM Shortcut to rebuild and collect static assets.
SET "SCRIPT_DIR=%~dp0"
CD "%SCRIPT_DIR%.."
npm run build-css
python.exe .\manage.py collectstatic --no-input
