# Changelog

All notable changes to the **Unchained Blades Exxiv (PSP) English Fan Translation** are documented in this file.

## [1.0.0] - 2026-12-05

### Added
- **Complete English Localization**: 100% of main story, event, camp, and tutorial scripts (674 `.kbd` files, 11,562 strings), Link Talk follower scripts (735 `.kbd` files, 1,125 strings), game database (`data_msg_txt.dat`, 6,104 lines), and system messages (`message.csv`, 506 lines).
- **138 Localized UI, HUD, Battle & Tutorial Textures**:
  - All 70/70 tutorial screens (`EVE_BG150.tpk`–`EVE_BG219.tpk`).
  - All 37 Anima orbs (`yamanaka/icon_item.gim`) converted from Japanese Kanji to clean graphic symbols matching *Unchained Blades* (Game 1) elemental orbs.
  - Dungeon map UI (`stage/map/fmp_frm.tpk` `Clear`, `stage/map/fmp_tex.gim` `[L][R] SWITCH`).
  - Unchain countdown (`battle/11ucn/ucn_tex.gim` `1 Stage Left`–`4 Stages Left`).
  - Battle command guide (`battle/20cmd/cmd_inf_guide.gim` aligned `□ REPEAT` and `△ Auto-Battle ON`) & 7 buff/debuff stat icons (`battle/20cmd/cmd_inf_status.gim`).
  - System menu maps, sort labels, status headers, and confirmation prompts (`mn_tool.gim`, `mn04_02_win.tpk`, `mn06_01.tpk`, `mn06_sv.tpk`, `mn06_04_win.tpk`, `com_win.gim`, `res_unc_wnd.tpk`, `me_help_button.gim`).
  - Clean `○ Examine` dungeon prompt (`stage/script/spt_examine.tpk`).
- **GitHub Pages Documentation Site** (`docs/index.html`) and full open-source build/patcher toolchain.

### Engine & Assembly Improvements (`EBOOT.BIN`)
- **Proportional Variable-Width Font (VWF)** for crisp English spacing.
- **PPSSPP Hardware Renderer Font Fix (Vulkan / OpenGL / D3D11)**: Central transparent-CLUT cache-key rotation inside `0x03A6DC` ensures Link Talk choices, personality boxes, and result banners render cleanly on default hardware rendering without Software Rendering.
- **Dynamic English Battle Log Width**: Updated blue battle log bar calculation (`0x0E6BBC`) so attack logs, damage logs, enemy selection, and victory banners expand dynamically to fit English text.
- **Centered Nameplates & Link Talk Boxes**: Recalibrated X-centering for Party Member nameplates (`0x05CB60`), NPC nameplates (`0x05CF3C`), Link Talk `Type:` personality boxes (`0x073C58`), and all 8 Link Talk yellow result banners (`0x070358`–`0x0749A8`) with zero PRX relocation conflicts.
- **English Default Rename Keyboard (OSK)**: Changed `SceUtilityOskData.inputtype` (`0x047238`) from Japanese-only (`0x5E00`) to English Latin (`0x000F`).

### Fixed & Polished
- Repaired 43 GIM texture headers (`frame_offset`) to eliminate visual artifacts in battle menus and UI windows.
- Unified all 458 black narration boxes across 142 `.kbd` files to a clean 52-character line width.
- Shortened 26 Dungeon Map `ICON HELP` labels (`message.csv`) to prevent overlapping text.
- Unified all 9 Follower Traits (`Wild`, `Calm`, `Playful`, `Serious`, `Refined`, `Flirty`, `Fierce`, `Bright`, `Earnest`) across Status menus and Link Talk (`≤ 7` chars, zero awkward mid-word wrapping).
- Tightened `△ SWITCH` button spacing (`me_help_button.gim`) to prevent overlap with `× BACK`.
- Full 19,840-entry QA pass eliminating leftover Japanese punctuation (`。`, `……`), excessive dot runs, cross-line `Miss Eremiya` → `Sis Eremiya` mismatches, and dialogue continuity slips (`lost their mind`).

## [0.2.0] - 2026-12-03
- Initial complete story/database draft translation, first VWF font prototype, and early tutorial image localization.

## [0.1.0] - 2026-11-30
- Initial CPK/KBD/GIM reverse-engineering toolkit and extraction pipeline for `NPJH-50648`.
