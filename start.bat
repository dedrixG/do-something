@echo off
setlocal
cd /d "%~dp0"

rem Prefer the py launcher. Fall back to python on PATH.
set "PY="
py -3 -c "import sys" >nul 2>&1
if not errorlevel 1 set "PY=py -3"
if not defined PY (
  python -c "import sys" >nul 2>&1
  if not errorlevel 1 set "PY=python"
)
if not defined PY (
  echo Python 3.10+ was not found.
  echo Get it from https://www.python.org/downloads/windows/
  echo or run: winget install Python.Python.3.13
  echo Tick "Add python to PATH", or use the py launcher.
  exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
  %PY% -m venv .venv
  if errorlevel 1 exit /b 1
)

".venv\Scripts\python.exe" -c "import PySide6" >nul 2>&1
if errorlevel 1 (
  ".venv\Scripts\python.exe" -m pip install -r requirements.txt
  if errorlevel 1 exit /b 1
)

".venv\Scripts\python.exe" do_something.py %*
exit /b %ERRORLEVEL%
