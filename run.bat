@echo off
echo ========================================
echo    NaturalSQL - SQL Agent
echo ========================================

:: Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found. Install Python 3.10+
    pause
    exit /b 1
)

:: Create venv if not exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

:: Activate
call venv\Scripts\activate

:: Install deps
echo Installing dependencies...
pip install --prefer-binary -r requirements.txt --quiet

:: Check API key
if "%ANTHROPIC_API_KEY%"=="" (
    echo.
    echo WARNING: ANTHROPIC_API_KEY is not set!
    set /p ANTHROPIC_API_KEY="Enter your Anthropic API key: "
)

echo.
echo Server starting at http://localhost:8000
echo Open your browser and go to: http://localhost:8000
echo Press Ctrl+C to stop
echo.

python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
pause
