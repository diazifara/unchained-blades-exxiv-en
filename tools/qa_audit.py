#!/usr/bin/env python3
"""
QA Audit Tool for Unchained Blades Exxiv (PSP) English Fan Translation.
Checks: leftover Japanese, control tag parity, font glyph coverage, line count & pixel width limits.
"""
import csv, json, re, sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TRANS = ROOT / "translations"
METRICS = ROOT / "tools/font_metrics.json"

TAG_RE = re.compile(r"\*{2,}\d+|<[a-zA-Z0-9]+>")
JP_STRICT = re.compile(r"[\u3040-\u309f\u30a1-\u30fa\u30fc-\u30ff\u4e00-\u9fff]")
DESC_KEYS = ("ARMOR", "ITEM_TXT", "WEAPON", "KEY_TEXT", "MONSTER_TEXT", "PSKILL_TEXT", "SKILL_TXT", "QUEST_ABOUT", "QUEST_ORDER", "QUEST_FINISH")

with open(METRICS, encoding="utf-8") as f:
    fm = json.load(f)
GLYPHS = {int(k): v for k, v in fm["glyphs"].items()} if "glyphs" in fm else {int(k): v for k, v in fm.items()}

def line_px(s: str) -> float:
    return sum(float(GLYPHS.get(ord(c), 14.0)) for c in TAG_RE.sub("", s))

def vis_len(s: str) -> int:
    return len(TAG_RE.sub("", s))

def main():
    csvs = (
        [TRANS / "message_csv.csv"]
        + sorted((TRANS / "data_msg").glob("*.csv"))
        + [TRANS / "cpk_kbd/extracted_commu_kbd.csv", TRANS / "cpk_kbd/extracted_script_kbd.csv"]
    )
    tot = 0
    errs = []
    for p in csvs:
        with open(p, encoding="utf-8-sig") as f:
            for idx, r in enumerate(csv.DictReader(f)):
                tot += 1
                jp, en = r.get("jp_text", ""), r.get("en_text", "")
                if not jp.strip():
                    continue
                if JP_STRICT.search(en):
                    errs.append(f"[JP] {p.name}#{idx}: {en}")
                if Counter(TAG_RE.findall(jp)) != Counter(TAG_RE.findall(en)):
                    errs.append(f"[TAG] {p.name}#{idx}: JP={jp} vs EN={en}")
                if any(ord(c) not in GLYPHS for c in TAG_RE.sub("", en).replace("\\n", "")):
                    errs.append(f"[GLYPH] {p.name}#{idx}: {en}")
                if p.name == "extracted_script_kbd.csv" and not (en.startswith("ID_") or en.startswith("\\nID_") or en.startswith("\\nCG") or "*TEMP*" in en or "CHOICE BUG" in en):
                    ls = en.split("\\n")
                    if len(ls) > max(3, len(jp.split("\\n"))) or any(vis_len(l) > 36 or line_px(l) > 266.0 for l in ls):
                        errs.append(f"[OVER] {p.name}#{idx}: {en}")
                elif p.name == "extracted_commu_kbd.csv":
                    ls = en.split("\\n")
                    if len(ls) > 3 or any(vis_len(l) > 36 or line_px(l) > 260.0 for l in ls):
                        errs.append(f"[OVER] {p.name}#{idx}: {en}")
                elif any(k in p.name for k in DESC_KEYS):
                    max_l = 4 if ("QUEST_ORDER" in p.name or "QUEST_FINISH" in p.name) else 3
                    ls = en.split("\\n")
                    if len(ls) > max_l or any(vis_len(l) > 36 or line_px(l) > 252.0 for l in ls):
                        errs.append(f"[OVER] {p.name}#{idx}: {en}")

    print(f"Audited {tot:,} rows across {len(csvs)} CSV files -> {len(errs)} error(s).")
    for e in errs[:30]:
        print(" ", e)
    sys.exit(1 if errs else 0)

if __name__ == "__main__":
    main()
