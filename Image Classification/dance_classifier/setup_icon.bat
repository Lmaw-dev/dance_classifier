@echo off
REM Setup App Icon for Dance Classifier

echo.
echo ========================================
echo Setting up App Icon
echo ========================================
echo.

REM Navigate to project directory
cd /d "%~dp0"

REM Get dependencies
echo Installing dependencies...
flutter pub get

REM Generate launcher icons
echo.
echo Generating launcher icons for all platforms...
flutter pub run flutter_launcher_icons

echo.
echo ========================================
echo Icon setup complete!
echo ========================================
echo.
echo Your app icon has been set for:
echo   - Android
echo   - iOS
echo.
echo Next: Run your app to see the new icon!
echo.
pause
