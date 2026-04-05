@echo off
setlocal EnableExtensions EnableDelayedExpansion

set "ROOT=%~dp0"
if "%ROOT:~-1%"=="\" set "ROOT=%ROOT:~0,-1%"

set "PYTHON=%ROOT%\.venv\Scripts\python.exe"
set "SERVER_DIR=%ROOT%\server"
set "CLIENT_DIR=%ROOT%\client"
set "REQUIREMENTS=%SERVER_DIR%\requirements.txt"
set "MANAGE_PY=%SERVER_DIR%\manage.py"
set "NODE_MODULES=%CLIENT_DIR%\node_modules"

if /I "%~1"=="-SetupOnly" set "SETUP_ONLY=1"
if /I "%~1"=="setuponly" set "SETUP_ONLY=1"
if /I "%~1"=="-RunMigrate" set "RUN_MIGRATE=1"
if /I "%~1"=="runmigrate" set "RUN_MIGRATE=1"

if not exist "%PYTHON%" (
    echo Python virtual environment not found: "%PYTHON%"
    exit /b 1
)

if not exist "%MANAGE_PY%" (
    echo Backend entry file not found: "%MANAGE_PY%"
    exit /b 1
)

where npm >nul 2>nul
if errorlevel 1 (
    echo npm not found. Install Node.js and make sure npm is available in PATH.
    exit /b 1
)

echo [1/4] Checking backend dependencies...
"%PYTHON%" -m pip install -r "%REQUIREMENTS%"
if errorlevel 1 exit /b 1

echo [2/4] Checking frontend dependencies...
if not exist "%NODE_MODULES%" (
    pushd "%CLIENT_DIR%"
    call npm install --legacy-peer-deps
    set "NPM_EXIT=!errorlevel!"
    popd
    if not "%NPM_EXIT%"=="0" exit /b %NPM_EXIT%
) else (
    echo Frontend dependencies already exist. Skipping npm install.
)

if defined RUN_MIGRATE (
    echo [3/4] Running database migrations...
    "%PYTHON%" "%MANAGE_PY%" migrate
    if errorlevel 1 exit /b 1
)

if defined SETUP_ONLY (
    echo Environment check and dependency install completed.
    exit /b 0
)

echo [3/4] Starting backend server...
start "Backend" cmd /k ""%PYTHON%" "%MANAGE_PY%" runserver 0.0.0.0:8000"

echo [4/4] Starting frontend server...
start "Frontend" cmd /k "cd /d "%CLIENT_DIR%" && npm run serve"

echo Frontend and backend start commands were launched.
echo Frontend: http://localhost:8080
echo Backend: http://127.0.0.1:8000
echo When the database is ready, run: start-dev.bat -RunMigrate
exit /b 0