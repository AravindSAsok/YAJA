@echo off
setlocal
cd /d "%~dp0.."
py -3 scripts\run_yaja.py
set "RESULT=%ERRORLEVEL%"
exit /b %RESULT%
