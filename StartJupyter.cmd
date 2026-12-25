@echo off
setlocal
cd /d "%~dp0" || exit /b 1
set "PY=.venv\Scripts\python.exe"
if exist "%PY%" goto packages
where py >nul 2>nul
if errorlevel 1 (
  python -m venv .venv || goto fail
) else (
  py -3 -m venv .venv || goto fail
)
:packages
"%PY%" -c "import sys; assert sys.version_info >= (3,10)" || goto fail
"%PY%" -m pip install -r requirements.txt || goto fail
set "JUPYTER_PREFER_ENV_PATH=1"
"%PY%" -m notebook server.ipynb
if errorlevel 1 goto fail
exit /b 0
:fail
echo Check Python 3.10+, Internet access and write permissions in this folder.
pause
exit /b 1
