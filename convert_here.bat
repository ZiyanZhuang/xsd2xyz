@echo off
setlocal
cd /d "%~dp0"

set "TARGETS=%*"
if "%TARGETS%"=="" set "TARGETS=."

if exist "%~dp0xsd2xyz.exe" (
    "%~dp0xsd2xyz.exe" %TARGETS%
) else (
    python "%~dp0xsd2xyz.py" %TARGETS%
)

echo.
pause
