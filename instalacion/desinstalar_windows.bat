@echo off
setlocal EnableExtensions
chcp 65001 >nul
set "DESTINO=%LOCALAPPDATA%\CuadernoDeCampo"
echo Se eliminaran "%DESTINO%" y los accesos directos de Cuaderno de Campo.
choice /m "Desea continuar"
if errorlevel 2 goto :fin
powershell -NoProfile -ExecutionPolicy Bypass -Command "$d=[Environment]::GetFolderPath('Desktop'); $m=Join-Path $env:APPDATA 'Microsoft\Windows\Start Menu\Programs'; Remove-Item -LiteralPath (Join-Path $d 'Cuaderno de Campo.lnk'),(Join-Path $m 'Cuaderno de Campo.lnk') -ErrorAction SilentlyContinue"
cd /d "%TEMP%"
rmdir /s /q "%DESTINO%"
echo Desinstalado. (El aplicativo no guardaba datos de personas, no queda nada mas.)
:fin
pause
endlocal
