@echo off
title KotOR 2 Desktop Driver (127.0.0.1:8081)
cd /d "%~dp0"
echo Demarrage du serveur local KotOR 2 Desktop Driver sur http://127.0.0.1:8081 ...
python kotor2_driver_server.py --host 127.0.0.1 --port 8081
pause
