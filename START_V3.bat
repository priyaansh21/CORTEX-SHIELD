@echo off
setlocal
chcp 65001 >nul
title HEALIX V3 // NEURAL CORTEX

echo ==================================================
echo    🧩 HEALIX V3: ML-POWERED MIGRATION AGENT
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

:: 3. INSTALL BACKEND DEPS
if not exist "venv\Lib\site-packages\fastapi" (
    echo [SETUP] Installing Backend & ML Dependencies...
    python -m pip install --upgrade pip
    pip install -r requirements.txt
)

:: 4. START SERVERS
echo.
echo [SYSTEM] Starting 2 Parallel Processes:
echo    1. FastAPI Neural Backend (Port 8000)
echo    2. React/Vite Frontend (Port 5173)
echo.

start "HEALIX BACKEND" /min cmd /k "venv\Scripts\activate && python server.py"

cd healix-frontend
echo [FRONTEND] Installing JS modules (if needed)...
if not exist "node_modules" call npm install

echo [FRONTEND] Launching UI...
call npm run dev

pause
