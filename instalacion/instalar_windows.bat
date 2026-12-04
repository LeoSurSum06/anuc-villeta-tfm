@echo off
setlocal EnableExtensions
chcp 65001 >nul
title Instalador de Cuaderno de Campo
echo.
echo  ============================================
echo   Cuaderno de Campo - instalador para Windows
echo  ============================================
echo.
set "ORIGEN=%~dp0.."
set "DESTINO=%LOCALAPPDATA%\CuadernoDeCampo"

rem ---- 1. Buscar Python 3.10 o superior ------------------------------------------------
set "PY="
where py >nul 2>nul
if %errorlevel%==0 (
  py -3 -c "import sys; sys.exit(0 if sys.version_info>=(3,10) else 1)" >nul 2>nul
  if not errorlevel 1 set "PY=py -3"
)
if not defined PY (
  where python >nul 2>nul
  if not errorlevel 1 (
    python -c "import sys; sys.exit(0 if sys.version_info>=(3,10) else 1)" >nul 2>nul
    if not errorlevel 1 set "PY=python"
  )
)
if not defined PY (
  echo [ERROR] No se encontro Python 3.10 o superior.
  echo         Instalelo desde https://www.python.org/downloads/ y marque la casilla
  echo         "Add python.exe to PATH". Luego vuelva a ejecutar este instalador.
  goto :fin
)
echo [1/5] Python encontrado: %PY%

rem ---- 2. Copiar el aplicativo ---------------------------------------------------------
echo [2/5] Copiando archivos a "%DESTINO%" ...
if not exist "%ORIGEN%\aplicativo\__main__.py" (
  echo [ERROR] Ejecute este archivo desde la carpeta "instalacion" del proyecto descomprimido.
  goto :fin
)
for %%D in (adaptativo api rag rutas aplicativo) do (
  robocopy "%ORIGEN%\%%D" "%DESTINO%\app\%%D" /E /NFL /NDL /NJH /NJS /NP /XD __pycache__ >nul
  if errorlevel 8 ( echo [ERROR] No se pudo copiar %%D & goto :fin )
)
copy /y "%ORIGEN%\requirements-aplicativo.txt" "%DESTINO%\app\" >nul
copy /y "%ORIGEN%\LICENSE" "%DESTINO%\app\" >nul
copy /y "%~dp0lanzar.bat" "%DESTINO%\" >nul
copy /y "%~dp0desinstalar_windows.bat" "%DESTINO%\" >nul
copy /y "%~dp0crear_acceso.ps1" "%DESTINO%\" >nul

rem ---- 3. Entorno virtual --------------------------------------------------------------
echo [3/5] Creando el entorno de Python (puede tardar un minuto) ...
%PY% -m venv "%DESTINO%\venv"
if errorlevel 1 ( echo [ERROR] No se pudo crear el entorno virtual. & goto :fin )

rem ---- 4. Dependencias -----------------------------------------------------------------
echo [4/5] Instalando NumPy, pandas y SciPy (requiere internet) ...
"%DESTINO%\venv\Scripts\python.exe" -m pip install --disable-pip-version-check -q -r "%DESTINO%\app\requirements-aplicativo.txt"
if errorlevel 1 (
  echo [ERROR] Fallo la descarga de paquetes. Revise su conexion a internet y vuelva a intentarlo.
  goto :fin
)

rem ---- 5. Accesos directos -------------------------------------------------------------
echo [5/5] Creando accesos directos ...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0crear_acceso.ps1" -Destino "%DESTINO%"
if errorlevel 1 echo [AVISO] No se pudo crear el acceso directo. Abra "%DESTINO%\lanzar.bat" manualmente.

echo.
echo  Instalacion terminada.
echo  Use el acceso directo "Cuaderno de Campo" del escritorio.
echo  Para quitarlo: "%DESTINO%\desinstalar_windows.bat"
:fin
echo.
pause
endlocal
