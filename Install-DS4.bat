@echo off
setlocal
cd /d "%~dp0"
echo Installing DualShock 4 symbols...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\install.ps1" -Action install -Pack ds4
echo.
pause
