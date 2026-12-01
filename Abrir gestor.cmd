@echo off
setlocal
cd /d "%~dp0"
py -3 -c "import sys" >nul 2>&1
if errorlevel 1 goto con_python
py -3 main.py
goto resultado
:con_python
python main.py
:resultado
if not errorlevel 1 exit /b 0
echo.
echo Si faltan dependencias, revisa la seccion de instalacion del README.md.
pause
exit /b 1
