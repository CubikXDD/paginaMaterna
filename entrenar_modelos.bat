@echo off
setlocal
cd /d "%~dp0"
set "PYTHONUTF8=1"
if not exist ".venv\Scripts\python.exe" (
  echo Ejecuta configurar.bat antes de entrenar.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" -m aprendizaje.reentrenar %*
if errorlevel 1 (
  echo No se completo el entrenamiento. Revisa los mensajes anteriores.
) else (
  ".venv\Scripts\python.exe" -m aprendizaje.auditar_calidad
)
pause
