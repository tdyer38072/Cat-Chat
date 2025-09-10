@echo off
echo ================================================================
echo     CAT CHAT v3.0 ULTIMATE LAUNCHER - Production Ready
echo ================================================================
echo.

:: Set working directory
cd /d "%~dp0"

:: Check if we're in the right directory
if not exist "backend\app_production_safe.py" (
    echo ERROR: Please run this from the CAT CHAT root directory
    echo Expected to find: backend\app_production_safe.py
    pause
    exit /b 1
)

echo [1/6] Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ and add it to your PATH
    pause
    exit /b 1
)
echo ✓ Python found

echo.
echo [2/6] Checking environment variables...
cd backend
python -c "import os; print('✓ OPENAI_API_KEY found' if os.getenv('OPENAI_API_KEY') else '⚠️ OPENAI_API_KEY not set'); print('✓ CLAUDE_API_KEY found' if os.getenv('CLAUDE_API_KEY') else '⚠️ CLAUDE_API_KEY not set')" 2>nul

echo.
echo [3/6] Installing/checking dependencies...
echo Installing core requirements...
pip install flask flask-cors python-dotenv requests psutil openai >nul 2>&1
if errorlevel 1 (
    echo Warning: Some packages may have failed to install
    echo Continuing anyway...
) else (
    echo ✓ Core dependencies installed
)

echo.
echo [4/6] Creating necessary directories...
if not exist "data" mkdir data
if not exist "logs" mkdir logs
if not exist "output" mkdir output
echo ✓ Directories created

echo.
echo [5/6] Starting CAT CHAT Production Server...
echo Architecture: Connection-Safe Flask + React Frontend
echo Server: http://localhost:5000
echo.
echo Starting in 3 seconds...
timeout /t 3 /nobreak >nul

echo.
echo ================================================================
echo                 CAT CHAT PRODUCTION SERVER
echo ================================================================
echo.
echo Available at: http://localhost:5000
echo Health Check: http://localhost:5000/api/health
echo Chat API: http://localhost:5000/api/chat
echo.
echo This version includes connection safety and graceful fallbacks.
echo Press Ctrl+C to stop the server
echo ================================================================
echo.

:: Launch the connection-safe production server
python app_production_safe.py

echo.
echo ================================================================
echo                    CAT CHAT SERVER STOPPED
echo ================================================================
pause
