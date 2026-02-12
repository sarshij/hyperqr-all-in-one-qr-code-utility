@echo off
setlocal enabledelayedexpansion

:: QR Code Scanner Launcher
:: This script launches the QR Code Scanner application

echo ========================================
echo    QR Code Scanner for Windows
echo ========================================
echo.

:: Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python 3.8 or higher from https://www.python.org/
    echo.
    pause
    exit /b 1
)

echo [OK] Python found
echo.

:: Check if required packages are installed
echo Checking dependencies...
python -c "import cv2; import pyzbar; import PIL; import pyperclip" >nul 2>&1
if errorlevel 1 (
    echo [WARNING] Some dependencies are missing
    echo.
    echo Installing required packages...
    python -m pip install -r requirements.txt
    if errorlevel 1 (
        echo [ERROR] Failed to install dependencies
        echo Please run: python -m pip install -r requirements.txt
        echo.
        pause
        exit /b 1
    )
)

echo [OK] All dependencies installed
echo.

:: Check for admin rights (optional, needed for WiFi features)
net session >nul 2>&1
if errorlevel 1 (
    echo [INFO] Not running as Administrator
    echo WiFi connection feature will request elevation when needed
    echo.
) else (
    echo [OK] Running with Administrator privileges
    echo.
)

:: Launch the application
echo Starting QR Code Scanner...
echo.
python main_gui.py

if errorlevel 1 (
    echo.
    echo [ERROR] Application exited with an error
    pause
)

endlocal
