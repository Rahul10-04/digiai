@echo off
title Smart Personal Expense Tracker - Test Suite
echo =======================================================
echo   Running Automated Test Suite (13 Test Cases)
echo =======================================================
echo.

if exist "%~dp0.venv\Scripts\python.exe" (
    "%~dp0.venv\Scripts\python.exe" "%~dp0test_expense_tracker.py"
) else (
    python "%~dp0test_expense_tracker.py"
)

echo.
pause
