@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Run setup.bat first or follow README.md.
  pause
  exit /b 1
)
echo Open http://127.0.0.1:5000 or the port shown below.
".venv\Scripts\python.exe" app.py
pause
