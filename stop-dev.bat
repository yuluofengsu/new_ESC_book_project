@echo off
setlocal EnableExtensions EnableDelayedExpansion

set "FOUND_ANY=0"

call :kill_port 8000
call :kill_port 8080

if "%FOUND_ANY%"=="0" (
    echo No frontend/backend process needed to be stopped.
)

exit /b 0

:kill_port
set "PORT=%~1"
set "FOUND_ON_PORT=0"

for /f "tokens=5" %%P in ('netstat -ano -p tcp ^| findstr /R /C:":%PORT% .*LISTENING"') do (
    set "FOUND_ANY=1"
    set "FOUND_ON_PORT=1"
    echo Stopping PID %%P on port %PORT%...
    taskkill /PID %%P /F >nul 2>nul
)

if "!FOUND_ON_PORT!"=="0" (
    echo No listening process found on port %PORT%.
)

exit /b 0