@echo off
setlocal
chcp 65001 >nul
title HEALIX V3 // NEURAL DASHBOARD

echo ==================================================
echo    🧩 HEALIX V3: STREAMLIT EDITION
echo ==================================================
echo.

cd /d "%~dp0"

:: 1. CHECK PYTHON
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python not found!
    pause
    exit /b
)

:: 2. SETUP VENV
if not exist "venv" (
    echo [SETUP] Creating Python Virtual Environment...
    python -m venv venv
)

echo [BOOT] Activating Neural Core...
call venv\Scripts\activate

:: 3. INSTALL DEPS
if not exist "venv\Lib\site-packages\sklearn" (
    echo [SETUP] Installing ML & Dashboard Dependencies...
    python -m pip install --upgrade pip
    pip install -r requirements.txt
)

:: 4. START DASHBOARD
echo.
echo [SYSTEM] Launching ML-Powered Neural Dashboard...
echo [INFO] Training Random Forest Model on Startup...
echo.

streamlit run app.py

pause
