@echo off
setlocal
cd /d "%~dp0"
if not exist "requirements.txt" goto extract
if not exist "run.py" goto extract
if not exist "panictype\__init__.py" goto extract
if not exist ".venv\Scripts\python.exe" (
  python -m venv .venv
  if errorlevel 1 goto pythonfailed
)
".venv\Scripts\python.exe" -c "import flask, flask_login, flask_wtf" >nul 2>&1
if errorlevel 1 (
  ".venv\Scripts\python.exe" -m pip install -r requirements.txt
  if errorlevel 1 goto depsfailed
)
echo.
echo Open http://127.0.0.1:4190 in your browser.
echo Keep this window open while playing. Press Ctrl+C to stop.
echo.
".venv\Scripts\python.exe" run.py
if errorlevel 1 goto runfailed
goto end
:extract
echo Extract the WHOLE downloaded ZIP first: right-click ZIP, Extract All.
echo Open the extracted IS218-Game-main folder, then double-click start-game.cmd.
echo Keep requirements.txt, run.py and the panictype folder together.
goto failed
:pythonfailed
echo Python setup failed. Install Python 3.12 or newer with Add Python to PATH.
goto failed
:depsfailed
echo Dependency installation failed. Check the error above and your internet connection.
goto failed
:runfailed
echo The app stopped with an error. Keep this message for troubleshooting.
:failed
echo See README.md for manual setup steps.
pause
:end
endlocal
