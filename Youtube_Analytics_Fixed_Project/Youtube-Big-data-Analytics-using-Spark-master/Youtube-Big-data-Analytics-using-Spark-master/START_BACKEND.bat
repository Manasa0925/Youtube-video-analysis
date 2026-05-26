@echo off
REM ============================================================================
REM PySpark YouTube Analytics Backend - Quick Start Script
REM ============================================================================

echo.
echo ================================================================================
echo     YouTube Analytics - PySpark Backend Launcher
echo ================================================================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org/
    pause
    exit /b 1
)

echo [✓] Python found
python --version

REM Check Java
java -version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Java is not installed or not in PATH
    echo Please install JDK 8+ from https://www.oracle.com/java/technologies/javase-downloads.html
    pause
    exit /b 1
)

echo [✓] Java found
java -version

REM Install/Update packages
echo.
echo [*] Installing/updating required packages...
pip install --upgrade flask pandas pyspark numpy seaborn matplotlib werkzeug >nul 2>&1

if errorlevel 1 (
    echo ERROR: Failed to install packages
    pause
    exit /b 1
)

echo [✓] All packages installed

REM Start backend
echo.
echo ================================================================================
echo Starting Backend Server...
echo ================================================================================
echo.
echo 🌐 Frontend will be available at: http://localhost:5000
echo 📊 API Base: http://localhost:5000/api
echo.
echo Press CTRL+C to stop the server
echo.
echo ================================================================================
echo.

python pyspark_backend.py

if errorlevel 1 (
    echo.
    echo ERROR: Backend failed to start
    echo.
    pause
    exit /b 1
)

pause
