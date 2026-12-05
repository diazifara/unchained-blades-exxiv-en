@echo off
echo ============================================================
echo  Opening download pages for required/optional tools:
echo  1. YACpkTool.exe  -> place in tools\ (Required)
echo  2. ffmpeg.exe     -> place in tools\ (Required for PMF video subs)
echo  3. xdelta3.exe    -> place in tools\ (Optional, for .xdelta patches)
echo ============================================================
start https://github.com/Brolijah/YACpkTool/releases
start https://www.gyan.dev/ffmpeg/builds/
start https://github.com/marco-calautti/DeltaPatcher/releases
pause
