@echo off
cd /d "%~dp0"
echo [Quick ISO] Building Unchained_Blades_Exxiv_EN.iso directly from output_iso without repacking all.cpk...
python tools\build_psp_iso.py output_iso Unchained_Blades_Exxiv_EN.iso
echo.
echo Done! Output ISO: Unchained_Blades_Exxiv_EN.iso
pause
