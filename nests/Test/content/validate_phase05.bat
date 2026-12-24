@echo off
setlocal
cd /d "%~dp0"
set PYTHONUTF8=1
python -B validate_phase05.py --live
set "result=%ERRORLEVEL%"
pause
exit /b %result%
