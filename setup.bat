@echo off
REM BVI Social Listening Dashboard - One-Time Setup Script
REM Installs all dependencies automatically

echo ========================================
echo BVI Social Listening Dashboard
echo Automated Setup
echo ========================================
echo.

echo [1/3] Installing Backend Dependencies...
cd /d "%~dp0server"
call npm install
if %errorlevel% neq 0 (
    echo [ERROR] Backend installation failed!
    pause
    exit /b 1
)
echo [SUCCESS] Backend dependencies installed
echo.

echo [2/3] Installing Frontend Dependencies...
cd /d "%~dp0client"
call npm install
if %errorlevel% neq 0 (
    echo [ERROR] Frontend installation failed!
    pause
    exit /b 1
)
echo [SUCCESS] Frontend dependencies installed
echo.

echo [3/3] Installing Python Dependencies...
cd /d "%~dp0python"
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo [ERROR] Python installation failed!
    pause
    exit /b 1
)
echo [SUCCESS] Python dependencies installed
echo.

echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo To start the dashboard, run: start.bat
echo To run the data pipeline, run: run_pipeline.bat
echo.
echo Configuration files:
echo   - .env (main configuration)
echo   - server/.env (backend config)
echo   - python/.env (pipeline config)
echo ========================================
pause
