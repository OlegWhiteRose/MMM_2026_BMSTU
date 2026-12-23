@echo off
cd /d "%~dp0"
if not exist results mkdir results
cd results || exit /b 1
python ..\model.py --sweep
pause
