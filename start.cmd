@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  py -3.12 -m venv .venv || goto fail
)
set "PY=.venv\Scripts\python.exe"
"%PY%" -m pip install -r requirements-dev.txt || goto fail
"%PY%" -m pytest -q || goto fail
if not exist .git (
  git init -b main || goto fail
)
echo Open http://127.0.0.1:5000/docs
"%PY%" -m flask --app app:create_app run
exit /b
:fail
echo Check Python 3.12, Git and the error above.
pause
exit /b 1
