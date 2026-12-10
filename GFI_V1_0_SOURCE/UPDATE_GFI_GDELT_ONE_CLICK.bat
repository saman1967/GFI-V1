@echo off
setlocal
cd /d "%~dp0"

echo ==========================================
echo   GFI - ONE CLICK GDELT UPDATE
echo ==========================================
echo.
if not exist "backend\app" (
  echo ERROR: Put this BAT in the GFI_V1_0_SOURCE folder,
  echo beside the backend, deployment, frontend and scripts folders.
  pause
  exit /b 1
)

docker info >nul 2>nul
if errorlevel 1 (
  echo ERROR: Docker Desktop is not running. Start Docker Desktop first.
  pause
  exit /b 1
)

echo Downloading the repaired GDELT collector from GitHub...
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
  "Invoke-WebRequest -UseBasicParsing -Uri 'https://raw.githubusercontent.com/saman1967/GFI-V1/main/GFI_V1_0_SOURCE/backend/app/collectors.py' -OutFile 'backend\app\collectors.py'"
if errorlevel 1 (
  echo ERROR: Could not download the updated source from GitHub.
  pause
  exit /b 1
)

echo Rebuilding only the GFI API container. Database volume is preserved...
docker compose -f "deployment\docker-compose.yml" up -d --build --force-recreate api
if errorlevel 1 (
  echo ERROR: Docker rebuild failed.
  pause
  exit /b 1
)

echo Waiting for API health...
for /l %%i in (1,1,30) do (
  curl -fsS http://127.0.0.1:8000/health >nul 2>nul
  if not errorlevel 1 goto HEALTH_OK
  timeout /t 2 /nobreak >nul
)
echo ERROR: API did not become healthy within 60 seconds.
docker compose -f "deployment\docker-compose.yml" logs --tail=60 api
pause
exit /b 1

:HEALTH_OK
echo GFI API is healthy:
curl -fsS http://127.0.0.1:8000/health
echo.
echo UPDATE COMPLETE. Open http://127.0.0.1:8000/docs
echo Run POST /api/v1/collect/run once to test GDELT.
echo Source status: http://127.0.0.1:8000/api/v1/sources/status
pause
