@echo off
echo Installing LAN Messenger Web Edition...
echo.

REM Check if Python is installed
where python >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo Python is not installed or not in your PATH.
    echo Please install Python 3.7 or later from https://www.python.org/downloads/
    echo.
    pause
    exit /b 1
)

REM Create virtual environment if it doesn't exist
if not exist venv (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt

echo.
echo Installation complete!
echo.
echo To start the LAN Messenger Web Edition, run:
echo   run_web_full.bat
echo.
echo To test the installation, run:
echo   python test_web_full.py
echo.
pause