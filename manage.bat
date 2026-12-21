@echo off
REM On Linux you can just call `./manage.py COMMAND`, but on Windows you probably will want to call
REM `python manage.py COMMAND`, which is a bit of extra work. This makes it so the user can call
REM `manage.bat COMMAND` (or just `manage COMMAND`) instead.
SET "SCRIPT_DIR=%~dp0"
python.exe "%SCRIPT_DIR%manage.py" %*
