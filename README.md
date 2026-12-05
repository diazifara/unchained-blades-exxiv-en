# Unchained Blades Exxiv — English Fan Translation

*UnchainBlades EXXiV • PSP (`NPJH-50648`) • Aligned with XSEED's Unchained Blades glossary*






[Download Patch (.xdelta)](https://www.google.com/search?q=https%3A%2F%2Fgithub.com%2Fdiazifara%2Funchained-blades-exxiv-en%2Freleases) · [Project Website](https://www.google.com/search?q=https%3A%2F%2Fdiazifara.github.io%2Funchained-blades-exxiv-en%2F) · [Changelog](https://www.google.com/search?q=https%3A%2F%2Fgithub.com%2Fdiazifara%2Funchained-blades-exxiv-en%2Fblob%2Fmain%2FCHANGELOG.md) · [Report a Bug](https://www.google.com/search?q=https%3A%2F%2Fgithub.com%2Fdiazifara%2Funchained-blades-exxiv-en%2Fissues)



Complete Japanese-to-English fan localization and engine patch for FuRyu's PSP dungeon RPG **Unchained Blades Exxiv**, keeping names and terminology consistent with XSEED Games' official localization of the first *Unchained Blades*.

## Screenshots

<img width="829" height="468" alt="Screenshot 2026-12-05 183558" src="https://github.com/user-attachments/assets/7adae883-da58-4766-988a-f79d7f2f060f" />
<img width="829" height="467" alt="Screenshot 2026-12-05 134015" src="https://github.com/user-attachments/assets/7aeb3e35-12db-4e8c-a2bf-a8cb2ad578ed" />
<img width="816" height="467" alt="Screenshot 2026-12-05 133903" src="https://github.com/user-attachments/assets/fac0ffed-38f2-4c4e-8820-190a247a9819" />
<img width="835" height="470" alt="Screenshot 2026-12-05 133740" src="https://github.com/user-attachments/assets/0c5ec77d-b77f-42fa-8d5f-075eaf75135b" />
<img width="826" height="469" alt="Screenshot 2026-12-05 090212" src="https://github.com/user-attachments/assets/4074227d-e3a8-419c-b16e-d94ec405f3fb" />
<img width="959" height="539" alt="Screenshot 2026-12-02 225850" src="https://github.com/user-attachments/assets/17a37f78-51f9-4fa6-9a56-13b6d8443244" />
<img width="959" height="539" alt="Screenshot 2026-12-02 225807" src="https://github.com/user-attachments/assets/a9975513-bbfa-48d0-af28-fc900a764dc2" />
<img width="959" height="539" alt="Screenshot 2026-12-02 225755" src="https://github.com/user-attachments/assets/2976dc16-7114-42ca-be67-37740e8b6661" />
<img width="959" height="539" alt="Screenshot 2026-12-02 225704" src="https://github.com/user-attachments/assets/36a49371-efb3-4455-97c9-50ea68b76673" />
<img width="959" height="539" alt="Screenshot 2026-12-02 225450" src="https://github.com/user-attachments/assets/6a44f6e4-7752-4a10-89db-f83633cd97b8" />



&lt;/details&gt;

## Translation Progress (`v1.0.0`)

| Component | Scope | Completion |
| :--- | :--- | :---: |
| **Story, Event, Camp & Dungeon Scripts** | 674 `.kbd` files (11,562 strings; 52-char narration boxes) | **100%** |
| **Link Talk (Follower Conversations)** | 735 `.kbd` files (1,125 strings) | **100%** |
| **Game Database (`data_msg_txt.dat`)** | 6,104 lines (items, skills, quests, bestiary) | **100%** |
| **System & Battle Messages (`message.csv`)** | 506 lines (combat log, map help, traits, UI) | **100%** |
| **Tutorial Screens (`EVE_BG150`–`219`)** | 70 / 70 screens | **100%** |
| **UI, HUD, Battle, Map & Anima Textures** | 138 localized textures (`.tpk` / `.gim`) | **100%** |
| **FMV Cutscene Subtitles** | 5 `.srt` files (`title`, `ending_1`–`ending_4`) | **100%** |
| **Engine Patches (`EBOOT.BIN`)** | VWF, Vulkan fix, battle log, centering, English OSK | **100%** |

## Key Features

- **Proportional English Font (VWF):** smooth variable-width spacing across dialogue, menus, and combat.
- **PPSSPP Default Hardware Renderer Fix:** rotates transparent `clut[0]` inside `0x03A6DC` so Link Talk choices, personality boxes (`Type: Playful`, etc.), and yellow result banners render cleanly on **Vulkan, OpenGL, and Direct3D 11** without Software Rendering.
- **Dynamic Battle Log Width:** expands blue combat log boxes (`0x0E6BBC`) to fit English attack, hit, damage, target-select, and victory lines.
- **Centered Nameplates & Banners:** recalibrated Party nameplates (`0x05CB60`), NPC nameplates (`0x05CF3C`), Link Talk `Type:` boxes (`0x073C58`), and all 8 yellow result banners (`0x070358`–`0x0749A8`) with zero PRX relocation conflicts.
- **English Default Rename Keyboard:** PSP OSK (`0x047238`) defaults to English Latin (`0x000F`) instead of Japanese.
- **37 Symbol Anima Orbs:** replaces all 37 Kanji Anima orbs in `yamanaka/icon_item.gim` with graphic symbols, reusing *Unchained Blades* elemental orbs for Fire, Ice, Thunder, Earth, and Dark.

## How to Apply

1. Dump your own legal Japanese UMD of **Unchained Blades Exxiv (`NPJH-50648`)** to an `.iso`.
2. Download `UnchainedBladesExxiv_EN_v1.0.0.xdelta` from [GitHub Releases](https://www.google.com/search?q=https%3A%2F%2Fgithub.com%2Fdiazifara%2Funchained-blades-exxiv-en%2Freleases).
3. Apply the patch with **Delta Patcher** (Apply patch mode), **xdelta UI**, or `APPLY_XDELTA_PATCH.bat`.
4. Play on **PPSSPP v1.20.4+** with default Vulkan settings.

## Notes & Testing Status

- **Opening movie credits & song title:** The original Japanese title and credits for the opening theme song remain in Japanese as in the original video.
- **Tested on:** PPSSPP v1.20.4 (Windows) with default Vulkan rendering, verified through the first dungeon (*Goddess's Sanctuary*).
- **Real PSP / Vita Adrenaline:** not yet tested—reports via [GitHub Issues](https://www.google.com/search?q=https%3A%2F%2Fgithub.com%2Fdiazifara%2Funchained-blades-exxiv-en%2Fissues) are welcome.

## Copyright Notice

No copyrighted game binaries or extracted original assets are hosted in this repository (`EBOOT.BIN`, `PARAM.SFO`, `all.cpk`, `.iso`, compiled `.kbd`/`.dat`, `.tpk`/`.gim`, or `.pmf`). If you need localized files for modding, apply the `.xdelta` patch to your own Japanese ISO and extract them with **UMDGen** or `UNPACK_CPK.bat`.

## Contributors & License

See [TUTORIAL\_EDIT\_AND\_BUILD.md](https://www.google.com/search?q=https%3A%2F%2Fgithub.com%2Fdiazifara%2Funchained-blades-exxiv-en%2Fblob%2Fmain%2Fdocs%2FTUTORIAL_EDIT_AND_BUILD.md) and [STYLE\_GUIDE\_AND\_GLOSSARY.md](https://www.google.com/search?q=https%3A%2F%2Fgithub.com%2Fdiazifara%2Funchained-blades-exxiv-en%2Fblob%2Fmain%2Fdocs%2FSTYLE_GUIDE_AND_GLOSSARY.md) for build workflow and glossary rules. Custom scripts, docs, and subtitle text are under the **MIT License** (`LICENSE`); *Unchained Blades Exxiv* assets and trademarks belong to **FuRyu Corporation**.
