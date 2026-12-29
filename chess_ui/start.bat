@echo off
title Stockfish 17.1 Chess UI
echo ===================================================
echo     Starting Stockfish 17.1 Chess UI...
echo ===================================================
cd /d "%~dp0"
python server.py
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERROR] Failed to start Python server. Please ensure Python is installed and added to PATH.
    pause
)
