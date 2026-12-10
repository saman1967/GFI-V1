@echo off
cd /d "%~dp0..\deployment"
docker compose up --build -d
docker compose ps
pause
