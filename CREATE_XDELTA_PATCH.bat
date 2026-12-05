@echo off
setlocal
title Create Unchained Blades Exxiv English Patch (.xdelta)
echo ============================================================
echo   Create a single .xdelta patch (Text + UI + Video + SFO)
echo ============================================================
echo.
set "XDELTA=tools\xdelta3.exe"
if not exist "%XDELTA%" set "XDELTA=xdelta3.exe"

set /p "ORIG=Drag and drop ORIGINAL Japanese ISO here, then press Enter: "
set "ORIG=%ORIG:"=%"
set /p "MOD=Drag and drop PATCHED English ISO here, then press Enter: "
set "MOD=%MOD:"=%"
set "OUT=UnchainedBladesExxiv_EN_v1.0.0.xdelta"

echo.
echo Generating %OUT% (this may take 1-2 minutes)...
"%XDELTA%" -e -9 -S djw -f -s "%ORIG%" "%MOD%" "%OUT%"
if errorlevel 1 (
    echo [ERROR] Failed to create .xdelta patch. Make sure tools\xdelta3.exe exists.
) else (
    echo.
    echo [SUCCESS] Created: %OUT%
)
pause
