@echo off
cd /d "%~dp0..\frontend"
if not exist pubspec.lock flutter create --platforms=android,windows .
flutter pub get
flutter build windows --release
if errorlevel 1 (
  echo Windows build failed. Check Flutter and Visual Studio C++ workload.
  pause
  exit /b 1
)
echo Windows build output: frontend\build\windows\x64\runner\Release\
pause
