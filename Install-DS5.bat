@echo off
setlocal
cd /d "%~dp0"
echo Installing DualSense symbols...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\install.ps1" -Action install -Pack ds5
echo.
pause
