@echo off
setlocal
title Apply Unchained Blades Exxiv English Patch (.xdelta)
echo ============================================================
echo   Apply Unchained Blades Exxiv English Patch (.xdelta)
echo ============================================================
echo.
set "XDELTA=tools\xdelta3.exe"
if not exist "%XDELTA%" set "XDELTA=xdelta3.exe"

set /p "ORIG=Drag and drop ORIGINAL Japanese ISO here, then press Enter: "
set "ORIG=%ORIG:"=%"
set /p "PATCH=Drag and drop .xdelta patch file here, then press Enter: "
set "PATCH=%PATCH:"=%"
set "OUT=UnchainedBladesExxiv_EN_v1.0.0.iso"

echo.
echo Patching ISO to %OUT%...
"%XDELTA%" -d -f -s "%ORIG%" "%PATCH%" "%OUT%"
if errorlevel 1 (
    echo [ERROR] Failed to apply .xdelta patch. Check your original ISO and xdelta3.exe.
) else (
    echo.
    echo [SUCCESS] Patched ISO created: %OUT%
)
pause
