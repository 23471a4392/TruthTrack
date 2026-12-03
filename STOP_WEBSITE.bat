@echo off
setlocal
echo Stopping TruthTrack servers...

taskkill /FI "WINDOWTITLE eq TruthTrack Backend*" /F /T >nul 2>&1
taskkill /FI "WINDOWTITLE eq TruthTrack Frontend*" /F /T >nul 2>&1

for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8000 " ^| findstr "LISTENING"') do (
  taskkill /PID %%a /F >nul 2>&1
)
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":5173 " ^| findstr "LISTENING"') do (
  taskkill /PID %%a /F >nul 2>&1
)

echo TruthTrack servers stopped.
endlocal
