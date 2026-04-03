@echo off
setlocal
cd /d "%~dp0"

if exist "%~dp0xsd2xyz_gui.exe" (
    start "" "%~dp0xsd2xyz_gui.exe"
) else (
    start "" pythonw "%~dp0xsd2xyz_gui.py"
)
