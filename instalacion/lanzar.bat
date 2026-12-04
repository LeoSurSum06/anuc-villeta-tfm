@echo off
setlocal
chcp 65001 >nul
title Cuaderno de Campo (cierre esta ventana para terminar)
cd /d "%~dp0app"
"%~dp0venv\Scripts\python.exe" -m aplicativo
if errorlevel 1 (
  echo.
  echo El aplicativo se cerro con un error. Si el puerto 8765 esta ocupado, use:
  echo     "%~dp0venv\Scripts\python.exe" -m aplicativo --puerto 8800
  pause
)
endlocal
