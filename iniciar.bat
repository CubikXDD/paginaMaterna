@echo off
setlocal
cd /d "%~dp0"
title Materna - Registro de gestantes
if not exist ".venv\Scripts\python.exe" (
  echo Primero ejecuta configurar.bat.
  pause
  exit /b 1
)
if not exist "scripts\iniciar.py" (
  echo Falta scripts\iniciar.py. Extrae la carpeta completa del proyecto.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" -u scripts\iniciar.py %*
set "MATERNA_EXIT=%ERRORLEVEL%"
if "%MATERNA_EXIT%"=="0" exit /b 0
echo.
echo No se pudo iniciar. Copia el mensaje anterior para revisar el problema.
pause
exit /b %MATERNA_EXIT%
