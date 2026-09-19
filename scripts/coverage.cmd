@echo off
REM Shortcut to run tests with coverage.
SET "SCRIPT_DIR=%~dp0"
CD "%SCRIPT_DIR%.."
coverage.exe run .\manage.py test
coverage.exe report
