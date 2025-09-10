@echo off
echo ================================================================
echo     CAT CHAT v3.0 MINIMAL LAUNCHER - Connection Safe
echo ================================================================
echo.

:: Set working directory
cd /d "%~dp0"

:: Check if we're in the right directory
if not exist "backend\minimal_server.py" (
    echo ERROR: Please run this from the CAT CHAT root directory
    echo Expected to find: backend\minimal_server.py
    pause
    exit /b 1
)

echo [1/4] Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ and add it to your PATH
    pause
    exit /b 1
)
echo ✓ Python found

echo.
echo [2/4] Installing basic dependencies...
cd backend
pip install flask flask-cors python-dotenv requests >nul 2>&1
if errorlevel 1 (
    echo Warning: Some packages may have failed to install
    echo Continuing anyway...
) else (
    echo ✓ Basic dependencies installed
)

echo.
echo [3/4] Checking environment...
if exist ".env" (
    echo ✓ Environment file found
) else (
    echo ⚠️ No .env file found - some features may be limited
)

echo.
echo [4/4] Starting CAT CHAT Minimal Server...
echo.
echo ================================================================
echo                 CAT CHAT MINIMAL SERVER
echo ================================================================
echo.
echo Available at: http://localhost:5000
echo Health Check: http://localhost:5000/api/health
echo Chat API: http://localhost:5000/api/chat
echo.
echo This is a minimal version for testing connections.
echo For full features, use ULTIMATE_CAT_CHAT_LAUNCHER.bat
echo.
echo Press Ctrl+C to stop the server
echo ================================================================
echo.

:: Launch the minimal server
python minimal_server.py

echo.
echo ================================================================
echo                    CAT CHAT SERVER STOPPED
echo ================================================================
pause
