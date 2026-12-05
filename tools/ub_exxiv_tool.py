#!/usr/bin/env python3
"""
Unchained Blades Exxiv (PSP) - Localization Toolset (JP -> EN)
==============================================================
Tool dasar yang aman dari error untuk ekstraksi, validasi, dan reinseri teks
dari file UTF-8 PSP:
  - PSP_GAME/USRDIR/data/message.csv
  - PSP_GAME/USRDIR/data/data_msg_txt.dat (+ data_msg_id.dat)

Fitur keamanan anti-error:
  1. Menjaga jumlah baris 100% persis sama (506 untuk message.csv, 6104 untuk data_msg_txt.dat).
  2. Menjaga encoding UTF-8 tanpa BOM, akhir baris CRLF (\\r\\n), dan akhiran ',x'.
  3. Menjaga seluruh tag kontrol (***1-3, <1>-<8>, <w>, <g>, <r>, <h>, <b>, <v>, <k>).
  4. Mencegah koma ASCII (',') merusak parser ',x' dengan konversi aman ke U+201A ('‚')
     yang lebar pikselnya identik (4.55 px) di font logGGDBI.ytfnt.
  5. Memvalidasi setiap karakter terhadap tabel glyph asli logGGDBI.ytfnt (0 karakter kotak/tofu).
  6. Menghitung lebar piksel nyata per baris (VWF) untuk mencegah teks keluar kotak UI.

Penggunaan:
  python ub_exxiv_tool.py extract
  python ub_exxiv_tool.py validate
  python ub_exxiv_tool.py build
  python ub_exxiv_tool.py verify-roundtrip
"""

import argparse
import csv
import hashlib
import json
import os
import re
import struct
import sys
from collections import Counter
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ORIG_DIR = BASE_DIR / "01_original"
EXTRACTED_DIR = BASE_DIR / "02_extracted"
TRANSLATED_DIR = BASE_DIR / "03_translated"
OUTPUT_DIR = BASE_DIR / "04_output_game_files"
TOOLS_DIR = BASE_DIR / "tools"

JP_REGEX = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff\uff00-\uffef]")
TAG_REGEX = re.compile(r"\*{2,}\d+|<[a-zA-Z0-9]+>")
SAFE_COMMA = "\u201a"  # Single Low-9 Quotation Mark: visual & width (4.55px) identical to ',' in logGGDBI.ytfnt


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def load_font_metrics() -> dict[int, float]:
    metrics_path = TOOLS_DIR / "font_metrics.json"
    if not metrics_path.exists():
        # Fallback: parse directly from 01_original/logGGDBI.ytfnt if available
        ytfnt = ORIG_DIR / "logGGDBI.ytfnt"
        if not ytfnt.exists():
            return {}
        data = ytfnt.read_bytes()
        metrics = {}
        for i in range(0, len(data), 12):
            cp, w, h, off, ox, oy, adv = struct.unpack_from("<HBBIbbH", data, i)
            if cp == 0x20 or w > 0:
                metrics[cp] = round(adv / 64.0, 2)
        return metrics
    raw = json.loads(metrics_path.read_text(encoding="utf-8"))
    return {int(k): float(v) for k, v in raw.items()}


def calc_max_line_px(text: str, font_metrics: dict[int, float]) -> float:
    if not text:
        return 0.0
    # Strip color/var tags before measuring display width
    cleaned = TAG_REGEX.sub("", text)
    lines = cleaned.split("\\n")
    max_px = 0.0
    for line in lines:
        px = sum(font_metrics.get(ord(ch), 14.0) for ch in line)
        if px > max_px:
            max_px = px
    return round(max_px, 2)


def parse_data_msg_id(path: Path) -> tuple[int, list[tuple[int, int, str]]]:
    data = path.read_bytes()
    total_lines, num_sections = struct.unpack_from("<HH", data, 0)
    raw_sections = []
    pos = 4
    for _ in range(num_sections):
        start_idx = struct.unpack_from("<H", data, pos)[0]
        name = data[pos + 2 : pos + 32].split(b"\x00")[0].decode("ascii")
        raw_sections.append((start_idx, name))
        pos += 32

    sections = []
    for i, (start_idx, name) in enumerate(raw_sections):
        end_idx = raw_sections[i + 1][0] if i + 1 < len(raw_sections) else total_lines
        sections.append((start_idx, end_idx, name))
    return total_lines, sections


def read_game_lines(path: Path) -> list[str]:
    raw = path.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        raise ValueError(f"{path.name} memiliki UTF-8 BOM yang tidak diharapkan.")
    text = raw.decode("utf-8")
    lines = text.split("\r\n")
    if lines and lines[-1] == "":
        lines = lines[:-1]
    result = []
    for idx, line in enumerate(lines):
        if not line.endswith(",x"):
            raise ValueError(f"{path.name} baris {idx} tidak diakhiri ',x': {line!r}")
        result.append(line[:-2])
    return result


def write_game_lines(path: Path, lines: list[str], safe_comma: bool = True) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    out_lines = []
    for idx, text in enumerate(lines):
        if "\r" in text or "\n" in text:
            raise ValueError(f"Baris {idx} mengandung raw newline! Gunakan literal '\\n'.")
        if safe_comma and "," in text:
            text = text.replace(",", SAFE_COMMA)
        out_lines.append(f"{text},x")
    payload = ("\r\n".join(out_lines) + "\r\n").encode("utf-8")
    path.write_bytes(payload)


def cmd_extract(seed_translated: bool = False) -> None:
    font_metrics = load_font_metrics()
    (EXTRACTED_DIR / "data_msg").mkdir(parents=True, exist_ok=True)

    # 1. Extract message.csv
    msg_orig = ORIG_DIR / "message.csv"
    msg_lines = read_game_lines(msg_orig)
    msg_rows = []
    for idx, jp in enumerate(msg_lines):
        tags = TAG_REGEX.findall(jp)
        msg_rows.append({
            "line_id": idx,
            "section": "MESSAGE_CSV",
            "has_jp": "YES" if JP_REGEX.search(jp) else "NO",
            "tags": " ".join(tags),
            "orig_px": calc_max_line_px(jp, font_metrics),
            "jp_text": jp,
            "en_text": "",
            "notes": "",
        })

    msg_csv_out = EXTRACTED_DIR / "message_csv.csv"
    _write_csv(msg_csv_out, msg_rows)
    (EXTRACTED_DIR / "message_csv.json").write_text(
        json.dumps(msg_rows, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"[OK] Extracted message.csv -> {len(msg_rows)} baris ({sum(1 for r in msg_rows if r['has_jp']=='YES')} JP)")

    # 2. Extract data_msg_txt.dat + data_msg_id.dat
    id_orig = ORIG_DIR / "data_msg_id.dat"
    txt_orig = ORIG_DIR / "data_msg_txt.dat"
    total_expected, sections = parse_data_msg_id(id_orig)
    dat_lines = read_game_lines(txt_orig)
    if len(dat_lines) != total_expected:
        raise ValueError(f"Jumlah baris data_msg_txt.dat ({len(dat_lines)}) != data_msg_id.dat ({total_expected})")

    all_dat_rows = []
    for sec_idx, (start, end, name) in enumerate(sections):
        sec_rows = []
        clean_name = name.rstrip("_")
        for local_i, global_i in enumerate(range(start, end)):
            jp = dat_lines[global_i]
            tags = TAG_REGEX.findall(jp)
            row = {
                "line_id": global_i,
                "section_idx": local_i,
                "section": clean_name,
                "has_jp": "YES" if JP_REGEX.search(jp) else "NO",
                "tags": " ".join(tags),
                "orig_px": calc_max_line_px(jp, font_metrics),
                "jp_text": jp,
                "en_text": "",
                "notes": "",
            }
            sec_rows.append(row)
            all_dat_rows.append(row)

        sec_file = EXTRACTED_DIR / "data_msg" / f"{sec_idx:02d}_{clean_name}.csv"
        _write_csv(sec_file, sec_rows)

    _write_csv(EXTRACTED_DIR / "data_msg_all.csv", all_dat_rows)
    (EXTRACTED_DIR / "data_msg_all.json").write_text(
        json.dumps(all_dat_rows, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    jp_total = sum(1 for r in all_dat_rows if r["has_jp"] == "YES")
    print(f"[OK] Extracted data_msg_txt.dat -> {len(all_dat_rows)} baris dalam {len(sections)} kategori ({jp_total} JP)")

    if seed_translated:
        (TRANSLATED_DIR / "data_msg").mkdir(parents=True, exist_ok=True)
        if not (TRANSLATED_DIR / "message_csv.csv").exists():
            _write_csv(TRANSLATED_DIR / "message_csv.csv", msg_rows)
        for sec_idx, (start, end, name) in enumerate(sections):
            clean_name = name.rstrip("_")
            src = EXTRACTED_DIR / "data_msg" / f"{sec_idx:02d}_{clean_name}.csv"
            dst = TRANSLATED_DIR / "data_msg" / f"{sec_idx:02d}_{clean_name}.csv"
            if not dst.exists():
                dst.write_bytes(src.read_bytes())
        print("[OK] Folder 03_translated/ telah disiapkan dengan template CSV siap terjemah.")


def _write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        return
    fieldnames = list(rows[0].keys())
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def _read_csv(path: Path) -> list[dict]:
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def _load_translated_lines() -> tuple[list[dict], list[dict]]:
    # Load message_csv
    msg_path = TRANSLATED_DIR / "message_csv.csv"
    if not msg_path.exists():
        msg_path = EXTRACTED_DIR / "message_csv.csv"
    msg_rows = _read_csv(msg_path)

    # Load data_msg from split category CSVs (preferred) or data_msg_all.csv
    id_orig = ORIG_DIR / "data_msg_id.dat"
    _, sections = parse_data_msg_id(id_orig)
    dat_rows = []
    for sec_idx, (start, end, name) in enumerate(sections):
        clean_name = name.rstrip("_")
        t_file = TRANSLATED_DIR / "data_msg" / f"{sec_idx:02d}_{clean_name}.csv"
        e_file = EXTRACTED_DIR / "data_msg" / f"{sec_idx:02d}_{clean_name}.csv"
        src = t_file if t_file.exists() else e_file
        dat_rows.extend(_read_csv(src))
    return msg_rows, dat_rows


def validate_rows(
    rows: list[dict],
    expected_count: int,
    label: str,
    font_metrics: dict[int, float],
    max_px_ratio: float = 1.65,
) -> tuple[list[str], list[str], int]:
    errors = []
    warnings = []
    translated_count = 0

    if len(rows) != expected_count:
        errors.append(f"[{label}] Jumlah baris salah: {len(rows)} (seharusnya {expected_count}).")
        return errors, warnings, translated_count

    for idx, row in enumerate(rows):
        line_id = int(row["line_id"])
        if line_id != idx:
            errors.append(f"[{label}] Urutan line_id rusak di baris {idx} (terbaca {line_id}).")

        jp = row["jp_text"]
        en = row["en_text"]
        active = en if en != "" else jp

        if en != "":
            translated_count += 1

        # 1. Empty placeholder check: never fill empty JP slots
        if jp == "" and en != "":
            errors.append(f"[{label} #{idx}] Slot kosong asli tidak boleh diisi: {en!r}")

        # 2. Raw newline check
        if "\r" in active or "\n" in active:
            errors.append(f"[{label} #{idx}] Mengandung newline asli! Gunakan '\\n' literal.")

        # 3. Control tag preservation check
        if en != "":
            jp_tags = Counter(TAG_REGEX.findall(jp))
            en_tags = Counter(TAG_REGEX.findall(en))
            if jp_tags != en_tags:
                errors.append(
                    f"[{label} #{idx}] Tag kontrol tidak cocok! Asli={dict(jp_tags)} vs EN={dict(en_tags)}"
                )

        # 4. Font glyph coverage check
        if font_metrics and en != "":
            cleaned = TAG_REGEX.sub("", en).replace("\\n", "")
            missing = sorted({f"{ch}(U+{ord(ch):04X})" for ch in cleaned if ord(ch) not in font_metrics})
            if missing:
                errors.append(f"[{label} #{idx}] Karakter tidak ada di font logGGDBI.ytfnt: {', '.join(missing)}")

        # 5. Pixel width warning
        if font_metrics and en != "":
            orig_px = float(row.get("orig_px") or calc_max_line_px(jp, font_metrics))
            en_px = calc_max_line_px(en, font_metrics)
            # Only warn if significantly wider than original AND wider than 180px
            if orig_px > 0 and en_px > max(orig_px * max_px_ratio, 180.0):
                warnings.append(
                    f"[{label} #{idx} {row.get('section','')}] Lebar EN ({en_px}px) jauh lebih panjang dari JP ({orig_px}px): {en[:60]}"
                )

        # 6. Raw ASCII comma notice (handled safely on build, just informational)
        if en != "" and "," in en:
            warnings.append(
                f"[{label} #{idx}] Mengandung koma ',' (akan otomatis dikonversi aman ke U+201A saat build)."
            )

    return errors, warnings, translated_count


def cmd_validate() -> bool:
    font_metrics = load_font_metrics()
    msg_rows, dat_rows = _load_translated_lines()
    total_expected, _ = parse_data_msg_id(ORIG_DIR / "data_msg_id.dat")

    e1, w1, t1 = validate_rows(msg_rows, 506, "message.csv", font_metrics)
    e2, w2, t2 = validate_rows(dat_rows, total_expected, "data_msg_txt.dat", font_metrics)

    all_errors = e1 + e2
    all_warnings = w1 + w2

    print("=== LAPORAN VALIDASI ===")
    print(f"message.csv     : {t1} / 506 baris terisi terjemahan")
    print(f"data_msg_txt.dat: {t2} / {total_expected} baris terisi terjemahan")
    print(f"Total ERROR     : {len(all_errors)}")
    print(f"Total WARNING   : {len(all_warnings)}")

    if all_errors:
        print("\n[!] ERROR KRITIS (wajib diperbaiki sebelum build):")
        for e in all_errors[:30]:
            print("  -", e)
        if len(all_errors) > 30:
            print(f"  ... dan {len(all_errors) - 30} error lainnya.")
        return False

    if all_warnings:
        print("\n[~] PERINGATAN (tidak memblokir build, tapi disarankan dicek):")
        for w in all_warnings[:20]:
            print("  -", w)
        if len(all_warnings) > 20:
            print(f"  ... dan {len(all_warnings) - 20} peringatan lainnya.")

    print("\n[OK] VALIDASI LULUS TANPA ERROR!")
    return True


def cmd_build(safe_comma: bool = True) -> None:
    if not cmd_validate():
        print("\n[ABORT] Build dibatalkan karena masih ada ERROR validasi.")
        sys.exit(1)

    msg_rows, dat_rows = _load_translated_lines()
    msg_out_lines = [r["en_text"] if r["en_text"] != "" else r["jp_text"] for r in msg_rows]
    dat_out_lines = [r["en_text"] if r["en_text"] != "" else r["jp_text"] for r in dat_rows]

    write_game_lines(OUTPUT_DIR / "message.csv", msg_out_lines, safe_comma=safe_comma)
    write_game_lines(OUTPUT_DIR / "data_msg_txt.dat", dat_out_lines, safe_comma=safe_comma)
    # Copy untouched data_msg_id.dat alongside for convenience
    (OUTPUT_DIR / "data_msg_id.dat").write_bytes((ORIG_DIR / "data_msg_id.dat").read_bytes())

    print(f"\n[OK] File game siap pakai ditulis ke: {OUTPUT_DIR}")
    print("  - message.csv")
    print("  - data_msg_txt.dat")
    print("  - data_msg_id.dat")
    if safe_comma:
        print("  (Mode safe-comma AKTIF: koma ASCII ',' dikonversi ke U+201A agar parser ',x' tidak error.)")


def cmd_verify_roundtrip() -> None:
    print("=== UJI ROUND-TRIP (BYTE-FOR-BYTE SHA-256) ===")
    tmp_out = OUTPUT_DIR / "_roundtrip_test"
    tmp_out.mkdir(parents=True, exist_ok=True)

    # Extract untouched originals -> rebuild -> compare SHA-256
    for fname in ["message.csv", "data_msg_txt.dat"]:
        orig_path = ORIG_DIR / fname
        lines = read_game_lines(orig_path)
        test_path = tmp_out / fname
        write_game_lines(test_path, lines, safe_comma=True)
        h_orig = sha256_file(orig_path)
        h_test = sha256_file(test_path)
        match = h_orig == h_test
        print(f"  {fname:18s}: {'PASS (100% IDENTIK)' if match else 'FAIL!'}")
        print(f"    ORIG: {h_orig}")
        print(f"    TEST: {h_test}")
        if not match:
            sys.exit(1)

    # Cleanup temp files
    for p in tmp_out.iterdir():
        p.unlink()
    tmp_out.rmdir()
    print("[OK] Semua uji round-trip LULUS 100% identik byte-per-byte!")


def main() -> None:
    parser = argparse.ArgumentParser(description="Unchained Blades Exxiv (PSP) Localization Toolset")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_ext = sub.add_parser("extract", help="Ekstrak semua teks JP dari 01_original/ ke 02_extracted/")
    p_ext.add_argument("--seed-translated", action="store_true", help="Salin template CSV ke 03_translated/")

    sub.add_parser("validate", help="Validasi hasil terjemahan di 03_translated/")

    p_bld = sub.add_parser("build", help="Validasi & bangun ulang file game di 04_output_game_files/")
    p_bld.add_argument("--raw-comma", action="store_true", help="Biarkan koma ASCII ',' tanpa konversi U+201A")

    sub.add_parser("verify-roundtrip", help="Uji round-trip byte-for-byte terhadap file asli")

    args = parser.parse_args()
    if args.cmd == "extract":
        cmd_extract(seed_translated=args.seed_translated)
    elif args.cmd == "validate":
        ok = cmd_validate()
        if not ok:
            sys.exit(1)
    elif args.cmd == "build":
        cmd_build(safe_comma=not args.raw_comma)
    elif args.cmd == "verify-roundtrip":
        cmd_verify_roundtrip()


if __name__ == "__main__":
    main()
