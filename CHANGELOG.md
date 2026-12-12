# Changelog

All notable changes to the **Unchained Blades Exxiv (PSP) English Fan Translation** are documented in this file.

## [1.0.2] - 2026-12-12

### Fixed
- **Real PSP Hardware FMV Black Screen (`tools/pmf_sub_muxer.py`)**: Fixed the black screen during chapter title movies and hardsubbed cutscenes on real PSP hardware (Media Engine / `sceMpeg` decoder) caused by `libx264` defaulting to `weightp=2`. Updated the encoder profile to strict real-PSP `Main@L2.1` (`weightp=0`, `refs=1`, `bf=0`, `slices=1`, `repeat-headers=1`, non-Sony SEI stripped, and `0xBB`+`0xBF` init packet pinned to Sector 0) and rebuilt all 13 patched `.pmf` videos (`title_chapter0.pmf`–`title_chapter7.pmf`, `title.pmf`, `ending_1.pmf`–`ending_4.pmf`) *(needs testing from real hardware users)*.
- **Cutscene Video Rebuild Flag (`build_all_en_iso.py`)**: Ensured `--force-video` cleanly overrides `--skip-video` and refreshes `cached_videos_en/` instead of reusing older cached videos.

## \[1.0.1\] - 2026-12-06

### Fixed

* **Boot Developer Logo (`hata/director/TITLE_LOGO.tpk`)**: Restored the original **ART** developer logo (`GIM #1`–`#2`) that previously rendered as dark gray boxes between the FuRyu and CRIWARE splash screens, and cleaned off-white edge fringes on the FuRyu and CRIWARE logos (`GIM #7`–`#11`) while preserving the English copyright notice.

* **4 Additional Localized UI Textures (138 → 142 total)**:

  * `battle/30res/res_itm_inf.tpk` & `battle/99com/com_itm_inf.tpk`: Localized item info headers (`消費` → `COST`, `範囲` → `AREA`) in matching antique bronze serif typography.

  * `yamanaka/town/town_sprite.gim`: Localized all 7 town map labels (`Roselle Cottage`, `Star Tavern`, `Campestre Co.`, `Sara's Workshop`, `Adara Bazaar`, `Gem Shop`, `To World Map`).

  * `yamanaka/caravan/cv_sprite.gim`: Localized all 3 caravan labels (`Nepeta Tent`, `Adara Bazaar`, `To World Map`).

* **Real Hardware Compatibility (`80010002` on PSP & PS Vita Adrenaline)**: Possible fix — rebuilt the release ISO via UMDGen v4.00 for standard ISO-9660 compliance *(needs testing from real hardware users)*.

### Engine & UI Polish (`EBOOT.BIN`)

* **VWF-Aware Nameplate X-Centering (`0x05CF3C` & `0x05CB60`)**: Upgraded NPC nameplate centering with narrow-character compensation (`i`, `j`, `l`) and calibrated Party nameplate centering (`(15 - strlen) * 4`) with zero PRX relocation conflicts—keeping wide names (`Archangel Zodias`, `Goddess Clunea`) and narrow-letter names (`Girl in Distress`, `Fiery Dragon`, `Angel`) centered cleanly inside the nameplate frame.

* **Inn Popup Centering (`0x14CE54` & `0x14D3C8`)**: Recalibrated English popup centering (`x = 240 - strlen * 4`) so status notices such as `No one needs healing.` sit dead center.

* **Concise Long Speaker Names**: Shortened `Demon Lord Deatholx` → `Deatholx` (`0x243940`), `Self-Proclaimed Watcher` → `The Watcher`, and `Boisterous Dragon` → `Fiery Dragon` (`message.csv`) so every speaker title fits comfortably without touching nameplate borders.

### Script & Dialogue Polish

* **Dramatic Silence Bubbles (255 lines across 114 `.kbd` files)**: Restored full-width continuous middle-dot ellipses (`…` + `。`, up to 42 dots + `。` per bubble) for pure-silence dialogue boxes without mid-line gaps or false positives on spoken lines (`...Ahaha!`, `...!`, `...?`).

* **Inn Tutorial Terminology**: Unified `Treat` / `Treatment` → `Heal` in `Tutorial_Inn.kbd` and `Tutorial_Inn_2.kbd` to match the Inn menu button.

* **Full 20,725-String Punctuation Cleanup**: Removed awkward `'...'` single-quote word wrappers across spoken dialogue (`0x0034`), narration (`0x0004`), Link Talk, and database text, and replaced 456 mid-sentence em-dashes (`—`) with natural commas or periods (preserving CRLF line endings and safe commas `‚` in `data_msg_txt.dat`).

### Tooling

* **Instant Video Cutscene Caching (`build_all_en_iso.py`)**: Added automatic `cached_videos_en/` backup and restore for all 5 hardsubbed `.pmf` cutscenes (`title.pmf`, `ending_1.pmf`–`ending_4.pmf`), eliminating lengthy FFmpeg re-encodes on subsequent rebuilds (use `--force-video` to force re-encoding).

## \[1.0.0\] - 2026-12-05

### Added

* **Complete English Localization**: 100% of main story, event, camp, and tutorial scripts (674 `.kbd` files, 11,562 strings), Link Talk follower scripts (735 `.kbd` files, 1,125 strings), game database (`data_msg_txt.dat`, 6,104 lines), and system messages (`message.csv`, 506 lines).

* **138 Localized UI, HUD, Battle & Tutorial Textures**:

  * All 70/70 tutorial screens (`EVE_BG150.tpk`–`EVE_BG219.tpk`).

  * All 37 Anima orbs (`yamanaka/icon_item.gim`) converted from Japanese Kanji to clean graphic symbols matching *Unchained Blades* (Game 1) elemental orbs.

  * Dungeon map UI (`stage/map/fmp_frm.tpk` `Clear`, `stage/map/fmp_tex.gim` `[L][R] SWITCH`).

  * Unchain countdown (`battle/11ucn/ucn_tex.gim` `1 Stage Left`–`4 Stages Left`).

  * Battle command guide (`battle/20cmd/cmd_inf_guide.gim` aligned `□ REPEAT` and `△ Auto-Battle ON`) & 7 buff/debuff stat icons (`battle/20cmd/cmd_inf_status.gim`).

  * System menu maps, sort labels, status headers, and confirmation prompts (`mn_tool.gim`, `mn04_02_win.tpk`, `mn06_01.tpk`, `mn06_sv.tpk`, `mn06_04_win.tpk`, `com_win.gim`, `res_unc_wnd.tpk`, `me_help_button.gim`).

  * Clean `○ Examine` dungeon prompt (`stage/script/spt_examine.tpk`).

* **GitHub Pages Documentation Site** (`docs/index.html`) and full open-source build/patcher toolchain.

### Engine & Assembly Improvements (`EBOOT.BIN`)

* **Proportional Variable-Width Font (VWF)** for crisp English spacing.

* **PPSSPP Hardware Renderer Font Fix (Vulkan / OpenGL / D3D11)**: Central transparent-CLUT cache-key rotation inside `0x03A6DC` ensures Link Talk choices, personality boxes, and result banners render cleanly on default hardware rendering without Software Rendering.

* **Dynamic English Battle Log Width**: Updated blue battle log bar calculation (`0x0E6BBC`) so attack logs, damage logs, enemy selection, and victory banners expand dynamically to fit English text.

* **Centered Nameplates & Link Talk Boxes**: Recalibrated X-centering for Party Member nameplates (`0x05CB60`), NPC nameplates (`0x05CF3C`), Link Talk `Type:` personality boxes (`0x073C58`), and all 8 Link Talk yellow result banners (`0x070358`–`0x0749A8`) with zero PRX relocation conflicts.

* **English Default Rename Keyboard (OSK)**: Changed `SceUtilityOskData.inputtype` (`0x047238`) from Japanese-only (`0x5E00`) to English Latin (`0x000F`).

### Fixed & Polished

* Repaired 43 GIM texture headers (`frame_offset`) to eliminate visual artifacts in battle menus and UI windows.

* Unified all 458 black narration boxes across 142 `.kbd` files to a clean 52-character line width.

* Shortened 26 Dungeon Map `ICON HELP` labels (`message.csv`) to prevent overlapping text.

* Unified all 9 Follower Traits (`Wild`, `Calm`, `Playful`, `Serious`, `Refined`, `Flirty`, `Fierce`, `Bright`, `Earnest`) across Status menus and Link Talk (`≤ 7` chars, zero awkward mid-word wrapping).

* Tightened `△ SWITCH` button spacing (`me_help_button.gim`) to prevent overlap with `× BACK`.

* Full 19,840-entry QA pass eliminating leftover Japanese punctuation (`。`, `……`), excessive dot runs, cross-line `Miss Eremiya` → `Sis Eremiya` mismatches, and dialogue continuity slips (`lost their mind`).

## \[0.2.0\] - 2026-12-03

* Initial complete story/database draft translation, first VWF font prototype, and early tutorial image localization.

## \[0.1.0\] - 2026-11-30

* Initial CPK/KBD/GIM reverse-engineering toolkit and extraction pipeline for `NPJH-50648`.