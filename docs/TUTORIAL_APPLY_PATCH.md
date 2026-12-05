# Tutorial: How to Patch *Unchained Blades Exxiv* (PSP)

## Prerequisites
1. Your own clean Japanese ISO of *Unchained Blades Exxiv* (`NPJH-50648`).
2. **Python 3.8+** installed on Windows.
3. **YACpkTool.exe** (https://github.com/Brolijah/YACpkTool/releases) placed in `tools/`.
4. **ffmpeg.exe** (https://www.gyan.dev/ffmpeg/builds/) placed in `tools/` *(required for `.pmf` cutscene subtitles; optional if skipping video)*.

## Step-by-Step Guide
1. Extract your Japanese `.iso` using 7-Zip, WinRAR, or UMDGen into `input_iso/` so it contains:
   ```text
   input_iso/
   ├── UMD_DATA.BIN
   └── PSP_GAME/
   ```
2. Run `DOWNLOAD_TOOLS.bat` if you need links to `YACpkTool.exe` and `ffmpeg.exe`, then place them inside `tools/`.
3. Double-click **`RUN_ALL_PATCH.bat`** (or run `python build_all_en_iso.py --build-iso`).
   - Automatically patches `PARAM.SFO`, all 1,405 `.kbd` scripts in `all.cpk` (including 6 Shift-JIS tutorial files), 25 UI textures, loose `.csv`/`.dat` text files, and 6 `.pmf` cutscene videos.
   - Builds `Unchained_Blades_Exxiv_EN.iso` directly in pure Python via `tools/build_psp_iso.py`.
   - *(Optional)* Use `RUN_PATCH_NO_VIDEO.bat` to skip `.pmf` re-encoding for faster testing.

## Important Note for PPSSPP / PSP
- **Disable or delete Data Install (`INSDIR/ALL.DNS`)** if previously enabled, otherwise the game will load cached Japanese text instead of the patched ISO files.
