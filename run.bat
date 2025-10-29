@echo off
REM ============================================================================
REM Semantic Kernel Tutorial - Run Script (Windows)
REM ============================================================================
REM Usage:
REM   run.bat stage1    - Run Stage 1
REM   run.bat stage2    - Run Stage 2
REM   run.bat stage3    - Run Stage 3
REM   run.bat stage4    - Run Stage 4
REM   run.bat stage5    - Run Stage 5 (requires MCP server)
REM   run.bat mcp       - Run MCP server only
REM ============================================================================

setlocal enabledelayedexpansion

REM Navigate to script directory
cd /d "%~dp0"

REM Check if command provided
if "%1"=="" (
    call :show_usage
    exit /b 1
)

REM Check if virtual environment exists
if not exist venv (
    echo ERROR: Virtual environment not found!
    echo.
    echo Please run the setup script first:
    echo   setup.bat
    echo.
    pause
    exit /b 1
)

REM Check if .env file exists
if not exist .env (
    echo ERROR: .env file not found!
    echo.
    echo Please run the setup script first:
    echo   setup.bat
    echo.
    pause
    exit /b 1
)

REM Check if .env is configured
findstr /C:"your-resource-name" .env >nul
if %errorlevel% equ 0 (
    echo WARNING: Azure OpenAI credentials not configured!
    echo.
    echo Please edit .env file with your actual credentials:
    echo   notepad .env
    echo.
    set /p continue="Continue anyway? (y/n): "
    if /i not "!continue!"=="y" exit /b 1
)

REM Activate virtual environment
call venv\Scripts\activate.bat
echo checkmark Virtual environment activated
echo.

REM Handle commands
set command=%1

if /i "%command%"=="stage1" goto run_stage1
if /i "%command%"=="stage2" goto run_stage2
if /i "%command%"=="stage3" goto run_stage3
if /i "%command%"=="stage4" goto run_stage4
if /i "%command%"=="stage5" goto run_stage5
if /i "%command%"=="mcp" goto run_mcp
if /i "%command%"=="help" goto show_usage
if /i "%command%"=="--help" goto show_usage
if /i "%command%"=="-h" goto show_usage

echo ERROR: Unknown command: %command%
echo.
call :show_usage
exit /b 1

:run_stage1
echo ============================================================
echo   Running: Stage 1 - Basic Azure OpenAI Connection
echo ============================================================
echo.
python stage1_basic_connection.py
pause
exit /b 0

:run_stage2
echo ============================================================
echo   Running: Stage 2 - Simple Skills
echo ============================================================
echo.
python stage2_simple_skills.py
pause
exit /b 0

:run_stage3
echo ============================================================
echo   Running: Stage 3 - Multi-Skill Orchestration
echo ============================================================
echo.
python stage3_multi_skill.py
pause
exit /b 0

:run_stage4
echo ============================================================
echo   Running: Stage 4 - Planner/Agent Behavior
echo ============================================================
echo.
python stage4_planner.py
pause
exit /b 0

:run_stage5
echo ============================================================
echo   Running: Stage 5 - MCP Tool Integration
echo ============================================================
echo.
echo INFO: Make sure the MCP server is running in another terminal:
echo   run.bat mcp
echo.
timeout /t 3 /nobreak >nul
python stage5_mcp_tool.py
pause
exit /b 0

:run_mcp
echo ============================================================
echo   Starting MCP Notes Server
echo ============================================================
echo.
echo INFO: The server will run on http://localhost:8000
echo INFO: Press Ctrl+C to stop the server
echo.
python mcp_notes_server.py
exit /b 0

:show_usage
echo ============================================================
echo   Semantic Kernel Tutorial - Run Script
echo ============================================================
echo.
echo Usage: %~nx0 ^<command^>
echo.
echo Commands:
echo   stage1    Run Stage 1: Basic Azure OpenAI Connection
echo   stage2    Run Stage 2: Simple Skills
echo   stage3    Run Stage 3: Multi-Skill Orchestration
echo   stage4    Run Stage 4: Planner/Agent Behavior
echo   stage5    Run Stage 5: MCP Tool Integration
echo   mcp       Run MCP Server (for Stage 5)
echo.
echo Examples:
echo   %~nx0 stage1
echo   %~nx0 mcp
echo.
exit /b 0
