@echo off
REM BVI Social Listening - Complete ETL Pipeline
REM Runs all data processing steps in sequence

echo ========================================
echo BVI Social Listening Pipeline
echo Starting Automated Data Processing
echo ========================================
echo.

cd /d "%~dp0python"

echo [Step 1/4] Downloading data from Apify...
python apify_to_storage.py
if %errorlevel% neq 0 (
    echo [ERROR] Apify download failed!
    exit /b 1
)
echo [SUCCESS] Download complete
echo.

timeout /t 5 /nobreak >nul

echo [Step 2/4] Transforming data to clean format...
python mongodb_transform.py
if %errorlevel% neq 0 (
    echo [ERROR] Data transformation failed!
    exit /b 1
)
echo [SUCCESS] Transformation complete
echo.

timeout /t 5 /nobreak >nul

echo [Step 3/4] Analyzing sentiment...
python sentiment_analysis.py
if %errorlevel% neq 0 (
    echo [ERROR] Sentiment analysis failed!
    exit /b 1
)
echo [SUCCESS] Sentiment analysis complete
echo.

timeout /t 5 /nobreak >nul

echo [Step 4/4] Assigning topics...
python topic_assignment.py
if %errorlevel% neq 0 (
    echo [ERROR] Topic assignment failed!
    exit /b 1
)
echo [SUCCESS] Topic assignment complete
echo.

echo ========================================
echo Pipeline Complete!
echo ========================================
echo All data has been processed successfully.
echo The dashboard will show updated data.
echo ========================================
