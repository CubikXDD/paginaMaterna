@echo off
setlocal
cd /d "%~dp0"
echo MATERNA - Configuracion del proyecto
call scripts\python_compatible.bat scripts\configurar.py
if errorlevel 1 (
  echo.
  echo No se completo la configuracion. Revisa el mensaje anterior.
  echo Si falta Python, instalalo desde https://www.python.org/downloads/windows/
  pause
  exit /b 1
)
echo.
echo Ahora abre iniciar.bat para ver la pagina.
pause
