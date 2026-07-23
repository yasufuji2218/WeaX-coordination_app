@echo off
setlocal

powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\start-web.ps1"
if errorlevel 1 (
  echo.
  echo WeaX failed to start. Review the error message above.
  pause
  exit /b 1
)
