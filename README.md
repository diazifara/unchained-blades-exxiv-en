# Unchained Blades Exxiv (PSP) — English Fan Translation (`v1.0.0`)

A complete Japanese-to-English fan localization and engine patch for **Unchained Blades Exxiv** (*UnchainBlades EXXiV*, PSP — `NPJH-50648`), built with full glossary continuity to XSEED Games' official localization of the first *Unchained Blades*.

> **Download the Patch (`.xdelta`):** Visit the **[Releases](../../releases)** page to download the ready-to-apply `v1.0.0` `.xdelta` patch.

---

## Translation Progress (`v1.0.0`)

| Component | Scope | Status | Completion |
| :--- | :--- | :--- | :---: |
| **Story, Event, Camp & Tutorial Scripts** | 674 `.kbd` files (11,562 strings) | Translated, unified 52-char narration boxes & QA audited | **100%** |
| **Link Talk (Follower Conversations)** | 735 `.kbd` files (1,125 strings) | Translated & QA audited | **100%** |
| **Game Database (`data_msg_txt.dat`)** | 6,104 lines (items, skills, quests, bestiary) | Translated & QA audited | **100%** |
| **System & Battle Messages (`message.csv`)** | 506 lines (combat log, map help, traits, UI) | Translated, shortened for UI fit & QA audited | **100%** |
| **Tutorial Screens (`EVE_BG150`–`219`)** | 70 / 70 screens | Localized with clean English typography | **100%** |
| **UI, HUD, Battle, Map & Anima Textures** | 138 localized textures (`.tpk` / `.gim`) | Localized (incl. 37 pure-symbol Anima orbs matching *Unchained Blades 1*) | **100%** |
| **Engine & Executable Patches (`EBOOT.BIN`)** | MIPS PRX assembly patches (0 reloc conflicts) | VWF, nameplate centering, Vulkan/OpenGL/D3D11 fix, dynamic battle log, English OSK | **100%** |
| **Movie Subtitles** | FMV `.srt` subtitle files | English subtitles included in this repository | **100%** |

---

## Key Features in `v1.0.0`

- **Proportional English Font (VWF)**: Smooth variable-width rendering across dialogue, menus, and combat.
- **PPSSPP Hardware Renderer Compatibility (Default Settings)**: Fixes the engine's dynamic font texture-cache issue so Link Talk choices, personality boxes (`Type: Playful`, etc.), and yellow result banners render reliably on **Vulkan, OpenGL, and Direct3D 11** without requiring Software Rendering.
- **Dynamic English Battle Log Width**: Blue battle log bars (`Ryuga attacks!`, `2 hit(s) on Cupid!`, enemy targeting, `Victory!`) automatically expand to fit English text just like the first *Unchained Blades*.
- **Centered Nameplates & Link Talk Banners**: Party member nameplates, NPC nameplates, Link Talk `Type:` boxes, and yellow result banners are all centered for proportional English text.
- **English Default Rename Keyboard**: The PSP On-Screen Keyboard (OSK) opens directly in English Latin input mode instead of Japanese Hiragana/Katakana.
- **37 Symbol-Based Anima Orbs**: All 37 Japanese Kanji Anima orbs in `icon_item.gim` are replaced with clean, instantly recognizable graphic symbols (using official *Unchained Blades 1* elemental orbs for Fire, Ice, Thunder, Earth, and Dark).

---

## General Notes & Untranslated Elements

- **Opening movie credits & song title:** The original Japanese title and credits for the opening theme song remain in Japanese as in the original video.
- **Battle glow layers:** Includes clean English glow layers for `Unchain` and `Burst` alongside the aligned `□ REPEAT` bar.

---

## Testing Status

- **Tested on:** **PPSSPP v1.20.4 (Windows)** with default **Vulkan** hardware rendering, verified through the **first dungeon (Goddess's Sanctuary)** including story cutscenes, camp talks, Link Talk, Unchain, battles, dungeon map, bestiary, and status menus.
- **Real PSP Hardware:** Not yet tested on original PSP hardware. Community test reports on real PSP / PS Vita Adrenaline are very welcome via [GitHub Issues](../../issues)!

---

## How to Apply the Patch

1. Dump your own legal Japanese UMD of **Unchained Blades Exxiv (`NPJH-50648`)** to an `.iso` file.
2. Download the `v1.0.0` `.xdelta` patch from **[Releases](../../releases)**.
3. Apply the patch using **xdelta UI**, **Delta Patcher**, or the included `APPLY_XDELTA_PATCH.bat` script.
4. Load the patched ISO in **PPSSPP v1.20.4+** (default Vulkan settings work out of the box) or on PSP/Adrenaline.

---

## What Is NOT Included in This Repository (Copyright Notice)

To respect copyright and keep this repository 100% clean and open source, **no copyrighted game binaries or extracted original assets** are hosted in Git:

- `EBOOT.BIN`, `PARAM.SFO`, `all.cpk`, or any `.iso` image
- Compiled `.kbd` binary scripts or binary `.dat` tables
- Original or patched `.tpk` / `.gim` game textures
- Original or re-encoded `.pmf` cutscenes / audio files

**Need the localized assets for modding or inspection?**  
Once you apply the official `.xdelta` patch from Releases to your own Japanese ISO, you can extract any patched file (`EBOOT.BIN`, `all.cpk`, `data/yamanaka/...`, `data/hata/...`, etc.) directly from your patched ISO using **UMDGen** or **CriPakTools** (`UNPACK_CPK.bat`).

---

## Building from Source (For Contributors)

See `docs/TUTORIAL_EDIT_AND_BUILD.md` and `docs/STYLE_GUIDE_AND_GLOSSARY.md` for full build instructions, glossary standards, and contributor guidelines.

## License

All custom scripts, patcher tools, documentation, and subtitle text in this repository are released under the **MIT License** (see `LICENSE`). All *Unchained Blades Exxiv* game assets and trademarks belong to **FuRyu Corporation**.
