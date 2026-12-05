# Contributing to Unchained Blades Exxiv EN Patch

Thank you for helping improve the English localization of *Unchained Blades Exxiv* (PSP)!

## Rules Before Submitting a Pull Request
1. **Never upload copyrighted game files** (`.iso`, `.cpk`, `.dat`, `.kbd`, `.ytfnt`). Only edit CSV files under `translations/`, scripts under `tools/`, or docs under `docs/`.
2. **Follow the Glossary & Style Guide**: Read `docs/STYLE_GUIDE_AND_GLOSSARY.md` to keep terminology consistent with *Unchained Blades* (XSEED Games).
3. **Respect Technical Tags & Line Limits**:
   - Keep all control tags (`***1`–`***3`, `<1>`–`<8>`, `<w>`, `<g>`, `<r>`, `<d>`, `<h>`, `<b>`, `<v>`, `<k>`) intact.
   - Use literal `\n` for line breaks inside CSV cells.
   - Max width: **36 chars / 266 px** (`script`), **36 chars / 260 px** (`commu`), **36 chars / 252 px** (`data_msg`), max **3 lines** per dialogue box.
4. **Run QA Audit**: Always run `python tools/qa_audit.py` (or double-click `VALIDATE_QA.bat`) and ensure **0 error(s)** before opening a PR.
