@echo off
setlocal
cd /d "%~dp0"
echo Removing DualSense / DualShock 4 symbols...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\install.ps1" -Action uninstall
echo.
pause
