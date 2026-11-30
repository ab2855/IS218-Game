@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  python -m venv .venv
  if errorlevel 1 goto failed
)
".venv\Scripts\python.exe" -c "import flask, flask_login, flask_wtf" >nul 2>&1
if errorlevel 1 (
  ".venv\Scripts\python.exe" -m pip install -r requirements.txt
  if errorlevel 1 goto failed
)
echo.
echo Open http://127.0.0.1:4190 in your browser.
echo Keep this window open while playing. Press Ctrl+C to stop.
echo.
".venv\Scripts\python.exe" run.py
goto end
:failed
echo.
echo Setup failed. Install Python 3.12 or newer with Add Python to PATH enabled.
echo See README.md for manual setup instructions.
pause
:end
endlocal
