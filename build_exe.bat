@echo off
setlocal
cd /d "%~dp0"

python -m PyInstaller ^
  --clean ^
  --noconfirm ^
  --onefile ^
  --name xsd2xyz ^
  --exclude-module matplotlib ^
  --exclude-module tkinter ^
  --exclude-module PyQt5 ^
  --exclude-module PyQt6 ^
  --exclude-module PySide2 ^
  --exclude-module PySide6 ^
  xsd2xyz.py

if errorlevel 1 (
    echo Build failed.
    exit /b 1
)

copy /y "%~dp0dist\xsd2xyz.exe" "%~dp0xsd2xyz.exe" >nul
echo Build finished: %~dp0xsd2xyz.exe
