@echo off
setlocal
chcp 65001 >nul
title CORTEX-SHIELD // OPERATOR

echo ==================================================
echo    CORTEX-SHIELD SYSTEM LAUNCHER
echo ==================================================
echo.

:: 1. Navigate to script directory
cd /d "%~dp0"

:: 2. Python Check
python --version >nul 2>&1
if %errorlevel% neq 0 goto ERROR_PYTHON

:: 3. Virtual Environment Setup
if exist "venv" goto ACTIVATE_VENV
echo [SETUP] Creating Neural Environment (venv)...
python -m venv venv
if %errorlevel% neq 0 goto ERROR_VENV

:ACTIVATE_VENV
echo [boot] Activating Environment...
call venv\Scripts\activate
python -m pip install --upgrade pip

:: 5. Install Dependencies
echo [setup] Checking Dependencies...
pip install -r requirements.txt
if %errorlevel% neq 0 goto ERROR_PIP

:: 6. Launch Application
echo.
echo [core] Initializing Cortex Shield Dashboard...
echo [info] Press Ctrl+C to stop the sever.
echo.

streamlit run app.py
goto END

:ERROR_PYTHON
echo [ERROR] Python is not installed or not in PATH.
echo Please install Python 3.10+ to proceed.
pause
exit /b

:ERROR_VENV
echo [ERROR] Failed to create virtual environment.
pause
exit /b

:ERROR_PIP
echo [ERROR] Failed to install dependencies.
pause
exit /b

:END
pause
