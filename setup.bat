@echo off
REM ============================================================================
REM Semantic Kernel Tutorial - Setup Script (Windows)
REM ============================================================================
REM This script will:
REM 1. Check if Python 3.8+ is installed
REM 2. Create a virtual environment
REM 3. Install all required dependencies
REM 4. Verify the installation
REM ============================================================================

setlocal enabledelayedexpansion

echo ============================================================
echo   Semantic Kernel Tutorial - Setup Script
echo ============================================================
echo.

REM Navigate to script directory
cd /d "%~dp0"
echo Current directory: %CD%
echo.

REM Check if Python is installed
echo Checking for Python installation...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH!
    echo.
    echo Please install Python 3.8 or higher from:
    echo   https://www.python.org/downloads/
    echo.
    echo Make sure to check "Add Python to PATH" during installation!
    echo.
    pause
    exit /b 1
)

REM Get Python version
for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo Found Python %PYTHON_VERSION%

REM Check Python version is 3.8 or higher
for /f "tokens=1,2 delims=." %%a in ("%PYTHON_VERSION%") do (
    set MAJOR=%%a
    set MINOR=%%b
)

if %MAJOR% lss 3 (
    echo ERROR: Python 3.8 or higher is required!
    echo Current version: %PYTHON_VERSION%
    echo.
    echo Please upgrade Python from: https://www.python.org/downloads/
    echo.
    pause
    exit /b 1
)

if %MAJOR% equ 3 if %MINOR% lss 10 (
    echo WARNING: Python 3.10 or higher is recommended!
    echo Current version: %PYTHON_VERSION%
    echo.
    echo Semantic Kernel 1.0+ requires Python 3.10+
    echo We'll install an older compatible version ^(0.9.x^) for Python %PYTHON_VERSION%
    echo.
    echo To get the latest features, please upgrade Python from:
    echo   https://www.python.org/downloads/
    echo.
    set /p continue="Continue with Python %PYTHON_VERSION%? (y/n): "
    if /i not "!continue!"=="y" exit /b 1
)

echo checkmark Python version OK
echo.

REM Create virtual environment
echo Creating virtual environment...
if exist venv (
    echo WARNING: Virtual environment already exists. Removing old one...
    rmdir /s /q venv
)

python -m venv venv
if %errorlevel% neq 0 (
    echo ERROR: Failed to create virtual environment!
    pause
    exit /b 1
)
echo checkmark Virtual environment created
echo.

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat
if %errorlevel% neq 0 (
    echo ERROR: Failed to activate virtual environment!
    pause
    exit /b 1
)
echo checkmark Virtual environment activated
echo.

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip --quiet
echo checkmark pip upgraded
echo.

REM Install dependencies
echo Installing dependencies (this may take a few minutes)...
echo.
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo ERROR: Failed to install dependencies!
    pause
    exit /b 1
)
echo.
echo checkmark All dependencies installed
echo.

REM Verify installation
echo Verifying installation...
python -c "import semantic_kernel; print('checkmark Semantic Kernel installed')"
python -c "from dotenv import load_dotenv; print('checkmark python-dotenv installed')"
python -c "import flask; print('checkmark Flask installed')"
python -c "import requests; print('checkmark Requests installed')"
echo.

REM Check .env file
echo Checking configuration...
if not exist .env (
    echo WARNING: .env file not found, creating from template...
    copy .env.example .env >nul
    echo checkmark .env file created
)

REM Check if .env has placeholder values
findstr /C:"your-resource-name" .env >nul
if %errorlevel% equ 0 (
    echo.
    echo WARNING: You need to configure your Azure OpenAI credentials!
    echo.
    echo Please edit the .env file and replace:
    echo   - AZURE_OPENAI_ENDPOINT with your actual endpoint
    echo   - AZURE_OPENAI_API_KEY with your actual API key
    echo   - AZURE_OPENAI_DEPLOYMENT_NAME with your deployment name
    echo.
    echo To edit: notepad .env
    echo.
) else (
    echo checkmark .env file configured
)

echo.
echo ============================================================
echo   checkmark Setup Complete!
echo ============================================================
echo.
echo Next steps:
echo.
echo 1. Configure your Azure OpenAI credentials:
echo    notepad .env
echo.
echo 2. Run any stage using the run script:
echo    run.bat stage1
echo    run.bat stage2
echo    run.bat stage3
echo    run.bat stage4
echo    run.bat stage5
echo.
echo Or run manually:
echo    venv\Scripts\activate
echo    python stage1_basic_connection.py
echo.
pause
