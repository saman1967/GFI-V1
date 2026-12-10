@echo off
cd /d "%~dp0..\frontend"
if not exist pubspec.lock flutter create --platforms=android,windows .
flutter pub get
flutter build apk --release
if errorlevel 1 (
  echo Android build failed. Check Flutter and Android SDK installation.
  pause
  exit /b 1
)
echo APK: frontend\build\app\outputs\flutter-apk\app-release.apk
pause
