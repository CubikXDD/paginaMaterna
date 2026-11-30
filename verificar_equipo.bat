@echo off
setlocal
cd /d "%~dp0"
call scripts\python_compatible.bat scripts\verificar_equipo.py
pause
