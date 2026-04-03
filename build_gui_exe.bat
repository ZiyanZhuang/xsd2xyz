@echo off
setlocal
cd /d "%~dp0"

python -m PyInstaller ^
  --clean ^
  --noconfirm ^
  --onefile ^
  --windowed ^
  --name xsd2xyz_gui ^
  xsd2xyz_gui.py

if errorlevel 1 (
    echo Build failed.
    exit /b 1
)

copy /y "%~dp0dist\xsd2xyz_gui.exe" "%~dp0xsd2xyz_gui.exe" >nul
echo Build finished: %~dp0xsd2xyz_gui.exe
