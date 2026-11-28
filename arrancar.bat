@echo off
rem Doble clic para arrancar AtiendeIA en Windows. Hace lo mismo que: py arrancar.py
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (
  py -3 arrancar.py %*
  goto fin
)
where python >nul 2>nul
if %errorlevel%==0 (
  python arrancar.py %*
  goto fin
)
echo No encuentro Python. Instalalo desde https://www.python.org/downloads/ marcando "Add python.exe to PATH".
:fin
pause
