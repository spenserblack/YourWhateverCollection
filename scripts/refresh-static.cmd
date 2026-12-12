@echo off
REM Shortcut to rebuild and collect static assets.
SET "SCRIPT_DIR=%~dp0"
CD "%SCRIPT_DIR%.."
where.exe /q pnpm

REM NOTE npm will fail with an error because the package manager is pnpm, but at least
REM that error message will explain that pnpm is required.
IF ERRORLEVEL 0 (
	pnpm run build-css
) ELSE (
	npm run build-css
)

python.exe .\manage.py collectstatic --no-input
