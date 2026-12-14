@echo off
setlocal
pushd "%~dp0" || exit /b 1
set "PYTHONHOME="
set "PYTHONPATH="
if exist ".venv\Scripts\python.exe" goto local
py -3.12 -c "import sys;sys.exit(sys.maxsize<=2**32)" >nul 2>&1
if not errorlevel 1 goto py312
py -3.11 -c "import sys;sys.exit(sys.maxsize<=2**32)" >nul 2>&1
if not errorlevel 1 goto py311
py -3.13 -c "import sys;sys.exit(sys.maxsize<=2**32)" >nul 2>&1
if not errorlevel 1 goto py313
python -c "import sys;sys.exit(sys.version_info[:2] not in ((3,11),(3,12),(3,13)) or sys.maxsize<=2**32)" >nul 2>&1
if not errorlevel 1 goto normal
echo Install Python 3.11, 3.12 or 3.13 64-bit from https://www.python.org/downloads/windows/
echo Select the Python launcher and Add python.exe to PATH. Reopen this file.
set "rc=1"
goto done
:local
".venv\Scripts\python.exe" start.py %*
goto status
:py312
py -3.12 start.py %*
goto status
:py311
py -3.11 start.py %*
goto status
:py313
py -3.13 start.py %*
goto status
:normal
python start.py %*
:status
set "rc=%errorlevel%"
:done
popd
if not "%rc%"=="0" echo See README.md for help. For an old environment, rename .venv and retry.
if not defined PROJECTS_MENU pause
exit /b %rc%
