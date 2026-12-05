# Tutorial: Editing Translations & Rebuilding

## Translation Source Files (`translations/`)
- `translations/message_csv.csv` — Battle UI, floor names, and system prompts (506 lines).
- `translations/data_msg/*.csv` — Items, weapons, armor, skills, monsters, and quests (30 CSV files, 6,104 slots).
- `translations/cpk_kbd/extracted_commu_kbd.csv` — Unchain / Follower dialogues (1,259 lines across 735 `.kbd` files).
- `translations/cpk_kbd/extracted_script_kbd.csv` — Story, camp skits, dungeons, shops, tutorials (11,422 lines across 670 `.kbd` files).

## Editing & Validation
1. Open any CSV in **VS Code**, **LibreOffice Calc**, or **Notepad++** (always save as **UTF-8**).
2. Edit only the **`en_text`** column. **Do not modify** `jp_text`, `offset_hex`, `str_idx`, or control tags (`***1`, `<1>`–`<8>`, `<w>`, `<g>`, `<r>`).
3. Use literal `\n` for line breaks (max 3 lines per dialogue box, max 36 chars / 252–266 px per line).
4. Run automated QA validation:
   ```bash
   python tools/qa_audit.py
   ```
   (Or double-click `VALIDATE_QA.bat`.) Ensure it reports **`0 error(s)`**.

## Rebuilding Binaries
1. To rebuild `message.csv`, `data_msg_txt.dat`, and `data_msg_id.dat`, place the original files in `01_original/` and run `python tools/ub_exxiv_tool.py build`.
2. ASCII commas `,` are automatically converted to safe `‚` (`U+201A`) during build so the game's `,x` argument parser does not truncate strings.
3. `.kbd` strings use `[u16 word_len][UTF-8 bytes + \x00 (+ \x00 if odd)]` where `word_len = padded_byte_len // 2`.
