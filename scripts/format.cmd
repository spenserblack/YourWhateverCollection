@echo off
REM Formats and checks using all the formatters and style checkers for this project.
where.exe /q pnpm

REM NOTE npm will fail with an error because the package manager is pnpm, but at least
REM that error message will explain that pnpm is required.
IF ERRORLEVEL 0 (
	pnpm run format
) ELSE (
	npm run format
)

pre-commit.exe run --all-files
