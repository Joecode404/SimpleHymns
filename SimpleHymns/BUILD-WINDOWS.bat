@echo off
cd /d "%~dp0"
py -3 pipeline.py publish
if errorlevel 1 exit /b 1
py -3 database_tools.py release
if errorlevel 1 exit /b 1
py -3 -m pip install pyinstaller==6.11.1
if errorlevel 1 exit /b 1
py -3 -m PyInstaller --noconfirm --onedir --windowed --name SimpleHymns --add-data "data;data" --add-data "config.json;." app.py
pause
