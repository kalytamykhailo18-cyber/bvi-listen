@echo off
REM BVI Social Listening Dashboard - Automated Startup Script
REM This script starts all services automatically

echo ========================================
echo BVI Social Listening Dashboard
echo Automated Startup
echo ========================================
echo.

REM Check if Node.js is installed
where node >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Node.js is not installed!
    echo Please install Node.js from https://nodejs.org/
    pause
    exit /b 1
)

REM Check if Python is installed
where python >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed!
    echo Please install Python from https://www.python.org/
    pause
    exit /b 1
)

echo [1/3] Starting Backend API Server...
start "BVI Dashboard - Backend API" cmd /k "cd /d "%~dp0server" && node server.js"
timeout /t 3 /nobreak >nul

echo [2/3] Starting Frontend Dashboard...
start "BVI Dashboard - Frontend" cmd /k "cd /d "%~dp0client" && npm run dev"
timeout /t 3 /nobreak >nul

echo [3/3] Services Started!
echo.
echo ========================================
echo Dashboard URLs:
echo ========================================
echo Backend API:  http://localhost:5001
echo Frontend:     http://localhost:5173
echo Health Check: http://localhost:5001/health
echo ========================================
echo.
echo Press any key to open dashboard in browser...
pause >nul

start http://localhost:5173

echo.
echo Dashboard is running!
echo Close the terminal windows to stop the services.
echo.
pause
