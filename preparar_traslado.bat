@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Ejecuta primero configurar.bat.
  pause
  exit /b 1
)
echo Creando un ZIP del proyecto SIN los registros guardados.
".venv\Scripts\python.exe" scripts\empaquetar.py
echo.
echo Para incluir registros: revisa docs\TRASLADAR_A_OTRA_PC.md.
pause
