@echo off
setlocal
set "MATERNA_PYTHON="
set "MATERNA_PY_VERSION="

rem Primero conserva el entorno valido de esta copia, si ya existe.
call :probar "%~dp0..\.venv\Scripts\python.exe"
if defined MATERNA_PYTHON goto ejecutar_python

rem Instalaciones habituales del instalador oficial de Python para Windows.
for %%V in (312) do (
  call :probar "%LOCALAPPDATA%\Programs\Python\Python%%V\python.exe"
  call :probar "%ProgramFiles%\Python%%V\python.exe"
  call :probar "%ProgramFiles(x86)%\Python%%V\python.exe"
)
if defined MATERNA_PYTHON goto ejecutar_python

rem Tambien admite una instalacion personalizada agregada al PATH.
for /f "delims=" %%P in ('where.exe python.exe 2^>nul') do call :probar "%%P"
if defined MATERNA_PYTHON goto ejecutar_python

rem Ultimo recurso: el lanzador, solicitando una version compatible concreta.
for %%V in (3.12) do call :probar_launcher %%V
if defined MATERNA_PY_VERSION goto ejecutar_launcher

echo No se encontro un Python compatible que pueda ejecutarse.
echo Instala Python 3.12 de 64 bits con pip. Consulta LEEME_PRIMERO.md.
exit /b 1

:ejecutar_python
"%MATERNA_PYTHON%" %*
exit /b %ERRORLEVEL%

:ejecutar_launcher
py -%MATERNA_PY_VERSION% %*
exit /b %ERRORLEVEL%

:probar
if defined MATERNA_PYTHON exit /b 0
if not exist "%~1" exit /b 1
"%~1" -c "import sys; sys.exit(0 if sys.version_info[:2] == (3, 12) and sys.maxsize > 2**32 else 1)" >nul 2>nul
if errorlevel 1 exit /b 1
set "MATERNA_PYTHON=%~1"
exit /b 0

:probar_launcher
if defined MATERNA_PY_VERSION exit /b 0
py -%~1 -c "import sys; sys.exit(0 if sys.version_info[:2] == (3, 12) and sys.maxsize > 2**32 else 1)" >nul 2>nul
if errorlevel 1 exit /b 1
set "MATERNA_PY_VERSION=%~1"
exit /b 0
