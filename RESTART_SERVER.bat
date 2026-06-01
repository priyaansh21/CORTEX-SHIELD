@echo off
echo [!] STOPPING CORTEX-SHIELD...
taskkill /F /IM python.exe /T 2>nul
taskkill /F /IM uvicorn.exe /T 2>nul

echo.
echo [!] CLEANING UP...
timeout /t 2 /nobreak >nul

echo.
echo [!] STARTING CORTEX-SHIELD (V4.5)...
echo     - Port: 8001
echo     - Backend: FastAPI (Sim Engine: ACTIVE)
echo.

call venv\Scripts\activate
start "CORTEX BACKEND" cmd /k "python -m uvicorn server:app --host 0.0.0.0 --port 8001"
start http://localhost:8001
