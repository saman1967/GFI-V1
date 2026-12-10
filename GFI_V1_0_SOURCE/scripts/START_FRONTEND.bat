@echo off
cd /d "%~dp0..\frontend"
if not exist pubspec.lock flutter create --platforms=android,windows .
flutter pub get
flutter run -d windows
pause
