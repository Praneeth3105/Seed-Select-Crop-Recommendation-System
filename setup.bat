@echo off
cd /d "%~dp0"
echo SeedSelect - install dependencies (internet required)
if not exist ".venv\Scripts\python.exe" (
  py -3.11 -m venv .venv
  if errorlevel 1 py -3.12 -m venv .venv
  if not exist ".venv\Scripts\python.exe" python -m venv .venv
)
if not exist ".venv\Scripts\python.exe" goto fail
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto fail
".venv\Scripts\python.exe" -m pip install -r requirements-soil.txt
if errorlevel 1 echo LiteRT installation failed. Core app may still run; use manual soil selection.
if not exist ".env" copy ".env.example" ".env" >nul
if exist "SeedSelect_Trained_Artifacts.zip" (
  ".venv\Scripts\python.exe" install_models.py
  if errorlevel 1 echo Model installation needs attention. See README.md.
)
echo Setup finished. Set your optional key in .env, then run start.bat.
pause
exit /b 0
:fail
echo Setup failed. Check Python 3.11 or 3.12, internet, and any administrator restrictions.
pause
exit /b 1
