@echo off
title Smart Personal Expense Tracker
echo =======================================================
echo   Launching Smart Personal Expense Tracker Desktop App
echo =======================================================
echo.

if exist "%~dp0.venv\Scripts\python.exe" (
    "%~dp0.venv\Scripts\python.exe" "%~dp0main.py"
) else (
    python "%~dp0main.py"
)

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERROR] Application closed with an error code: %ERRORLEVEL%
    pause
)
