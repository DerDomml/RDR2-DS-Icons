@echo off
setlocal
cd /d "%~dp0"
echo Choose the button symbols:
echo   1. DualSense  (Create button)
echo   2. DualShock 4 (Share button)
echo.
set /p choice=Type 1 or 2 and press Enter: 
if "%choice%"=="1" (
  powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\install.ps1" -Action install -Pack ds5
) else if "%choice%"=="2" (
  powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\install.ps1" -Action install -Pack ds4
) else (
  echo Please run Configure.bat again and type 1 or 2.
)
echo.
pause
