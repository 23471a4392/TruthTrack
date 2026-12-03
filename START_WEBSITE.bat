@echo off
setlocal enabledelayedexpansion
cd /d "%~dp0"

echo =====================================================
echo   TruthTrack - AI News Verification Platform
echo   "Question Every Claim. Discover the Truth."
echo =====================================================

where python >nul 2>&1 || (
  echo [ERROR] Python 3.10+ is required and was not found in PATH.
  pause
  exit /b 1
)

where node >nul 2>&1 || (
  echo [ERROR] Node.js 18+ is required and was not found in PATH.
  pause
  exit /b 1
)

if not exist ".env" (
  if exist ".env.example" (
    copy ".env.example" ".env" >nul
    echo [INFO] Created .env from .env.example (Demo/Local Mode enabled).
  )
)

if not exist "backend\.venv\Scripts\python.exe" (
  echo [INFO] Creating Python virtual environment...
  python -m venv backend\.venv
  backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
)

if not exist "frontend\node_modules" (
  echo [INFO] Installing frontend dependencies...
  pushd frontend
  call npm install
  popd
)

echo [INFO] Starting FastAPI backend on http://127.0.0.1:8000 ...
start "TruthTrack Backend" cmd /k "cd /d "%~dp0backend" && .venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000"

timeout /t 3 /nobreak >nul

echo [INFO] Starting Vite frontend on http://localhost:5173 ...
start "TruthTrack Frontend" cmd /k "cd /d "%~dp0frontend" && npm run dev -- --port 5173"

timeout /t 3 /nobreak >nul
start "" "http://localhost:5173"

echo [READY] TruthTrack is running!
echo   Frontend: http://localhost:5173
echo   Backend API Docs: http://127.0.0.1:8000/docs
echo   Demo Account: demo@truthtrack.local / TruthTrack2026!
echo   Run STOP_WEBSITE.bat to stop the servers.
endlocal
