#!/usr/bin/env python3
"""
================================================================================
  Unchained Blades Exxiv (PSP / NPJH-50648) — ALL-IN-ONE English ISO Patcher
================================================================================
Injects ALL translated assets into an extracted Japanese ISO directory
(`input_iso/`) and outputs a complete English directory (`output_iso/`),
optionally building a playable `.iso` file in pure Python.

What gets patched automatically:
  1. PSP Metadata        : PSP_GAME/PARAM.SFO ("Unchained Blades Exxiv")
  2. Full Game Text      : 18,142 active JP lines (19,291 total rows, 0 errors):
                           - message.csv (506 lines)
                           - data_msg_txt.dat + data_msg_id.dat (4,979 active)
                           - commu_EN_kbd_files.zip (735 .kbd files in all.cpk)
                           - script_EN_Batch5B_COMPLETE_kbd.zip (670 .kbd files
                             in all.cpk, including 6 Shift-JIS tutorial files)
  3. UI Textures         : 25 patched UI textures (.tpk / .gim), both inside
                           all.cpk and loose files in PSP_GAME/USRDIR/data/hata/director/
  4. Cutscene Videos     : English hardsubs + lossless ATRAC3+ audio remux
                           (PSMF0015) for 6 .pmf videos:
                           opening.pmf, title.pmf, ending_1..4.pmf
                           (requires ffmpeg; skip with --skip-video)
  5. Pure-Python ISO     : Optional --build-iso builds Unchained_Blades_Exxiv_EN.iso
                           directly from output_iso/ without external ISO tools.

Usage:
  python build_all_en_iso.py --build-iso          (Patch ALL + build .iso)
  python build_all_en_iso.py --skip-video         (Patch Text + UI + PARAM.SFO only)
  python build_all_en_iso.py --only-video         (Re-patch 6 .pmf videos in output_iso)
  python build_all_en_iso.py --bitrate 1000k      (Set PMF video bitrate, default 768k)
  python build_all_en_iso.py --font-size 18       (Set subtitle font size, default 18)
"""

import argparse
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
INPUT_ISO_DIR = BASE_DIR / "input_iso"
OUTPUT_ISO_DIR = BASE_DIR / "output_iso"
PATCH_DIR = BASE_DIR / "patch_data"
SUB_DIR = PATCH_DIR / "subtitles"
TOOLS_DIR = BASE_DIR / "tools"
WORK_CPK = BASE_DIR / "_work_unpacked_cpk"

# Auto-detect if user extracted FIX_PACK into a subfolder inside the main patcher folder
if not INPUT_ISO_DIR.exists() and (BASE_DIR.parent / "input_iso").exists():
    print(f"[AUTO-FIX] Detected extraction inside subfolder: {BASE_DIR.name}/")
    print(f"[AUTO-FIX] Copying v0.2.18 patch files into main folder: {BASE_DIR.parent} ...")
    parent_patch = BASE_DIR.parent / "patch_data"
    parent_patch.mkdir(parents=True, exist_ok=True)
    if PATCH_DIR.is_dir():
        for src_f in PATCH_DIR.iterdir():
            if src_f.is_file():
                shutil.copy2(src_f, parent_patch / src_f.name)
                print(f"  -> Updated patch_data/{src_f.name}")
    for py_name in ("build_all_en_iso.py", "unpack_cpk.py"):
        if (BASE_DIR / py_name).is_file():
            shutil.copy2(BASE_DIR / py_name, BASE_DIR.parent / py_name)
    BASE_DIR = BASE_DIR.parent
    INPUT_ISO_DIR = BASE_DIR / "input_iso"
    OUTPUT_ISO_DIR = BASE_DIR / "output_iso"
    PATCH_DIR = BASE_DIR / "patch_data"
    SUB_DIR = PATCH_DIR / "subtitles"
    TOOLS_DIR = BASE_DIR / "tools"
    WORK_CPK = BASE_DIR / "_work_unpacked_cpk"

# Original JP and patched EN file sizes of the 6 Shift-JIS tutorial .kbd files in all.cpk (safe on non-JP Windows)
ORIG_TUT_SIZES = [1168, 660, 1248, 1222, 294, 1886]
EN_TUT_SIZES = [944, 510, 764, 902, 268, 1344]

CACHED_VIDEOS_DIR = BASE_DIR / "cached_videos_en"

TARGET_PMFS = [
        "title.pmf",
    "ending_1.pmf",
    "ending_2.pmf",
    "ending_3.pmf",
    "ending_4.pmf",
]


def find_tool(names: list[str]) -> Path | None:
    for name in names:
        for base in [TOOLS_DIR, BASE_DIR]:
            p = base / name
            if p.exists():
                return p
            for hit in base.rglob(name):
                if hit.is_file():
                    return hit
        which = shutil.which(name)
        if which:
            return Path(which)
    return None


def find_iso_root(search_dir: Path) -> Path | None:
    """Locate the directory containing PSP_GAME/ (supports nested subfolder)."""
    if (search_dir / "PSP_GAME").is_dir():
        return search_dir
    for p in search_dir.rglob("PSP_GAME"):
        if p.is_dir():
            return p.parent
    return None


def copy_iso_tree(src_root: Path, dst_root: Path):
    """Copy the full extracted Japanese ISO structure to output_iso/."""
    if dst_root.exists():
        print(f"[INFO] Cleaning previous directory: {dst_root.name}/ ...")
        shutil.rmtree(dst_root)
    print(f"[1/5] Copying extracted ISO from {src_root.name}/ to {dst_root.name}/ ...")
    shutil.copytree(src_root, dst_root)
    print("[OK] Original ISO tree copied to output_iso/.")


def patch_extra_assets(out_root: Path) -> tuple[bool, bool, int, int]:
    """Automatically inject patched EBOOT.BIN, ICON0.PNG, 8 EN chapter PMFs, and prebuilt clean title.pmf."""
    eboot_ok = False
    src_eb = PATCH_DIR / "EBOOT.BIN"
    dst_eb = out_root / "PSP_GAME" / "SYSDIR" / "EBOOT.BIN"
    if src_eb.exists() and dst_eb.parent.is_dir():
        shutil.copy2(src_eb, dst_eb)
        print("[OK] EBOOT.BIN patched (VWF font + Nameplate X-centering + 293 EN strings)")
        eboot_ok = True

    icon_ok = False
    src_ic = PATCH_DIR / "ICON0.PNG"
    dst_ic = out_root / "PSP_GAME" / "ICON0.PNG"
    if src_ic.exists() and dst_ic.parent.is_dir():
        shutil.copy2(src_ic, dst_ic)
        print("[OK] ICON0.PNG patched -> English game icon")
        icon_ok = True
    src_p1 = PATCH_DIR / "PIC1.PNG"
    if src_p1.exists() and dst_ic.parent.is_dir():
        shutil.copy2(src_p1, out_root / "PSP_GAME" / "PIC1.PNG")
        print("[OK] PIC1.PNG patched -> English background art")

    movie_dir = out_root / "PSP_GAME" / "USRDIR" / "data" / "movie"
    ch_cnt = 0
    ch_src = PATCH_DIR / "chapter_movies"
    if ch_src.is_dir() and movie_dir.is_dir():
        for pmf in sorted(ch_src.glob("title_chapter*.pmf")):
            shutil.copy2(pmf, movie_dir / pmf.name)
            ch_cnt += 1
        print(f"[OK] Injected {ch_cnt} English chapter title videos (title_chapter0..7.pmf)")

    pre_cnt = 0
    pre_src = PATCH_DIR / "prebuilt_movies"
    if pre_src.is_dir() and movie_dir.is_dir():
        for pmf in sorted(pre_src.glob("*.pmf")):
            if (SUB_DIR / (pmf.stem + ".srt")).exists():
                print(f"[INFO] Removing stale prebuilt_movies/{pmf.name} so fresh {pmf.stem}.srt is used.")
                try:
                    pmf.unlink()
                except Exception:
                    pass
                continue
            shutil.copy2(pmf, movie_dir / pmf.name)
            pre_cnt += 1
        if pre_cnt:
            print(f"[OK] Injected {pre_cnt} prebuilt clean subbed cutscene(s)")

    return eboot_ok, icon_ok, ch_cnt, pre_cnt


def patch_param_sfo(out_root: Path) -> bool:
    src_sfo = PATCH_DIR / "PARAM.SFO"
    dst_sfo = out_root / "PSP_GAME" / "PARAM.SFO"
    if src_sfo.exists() and dst_sfo.parent.is_dir():
        shutil.copy2(src_sfo, dst_sfo)
        print("[OK] PARAM.SFO patched -> 'Unchained Blades Exxiv'")
        return True
    print("[WARN] PARAM.SFO not found, skipped.")
    return False


def patch_cpk_and_data(out_root: Path, yacpk: Path) -> tuple[int, int, int]:
    """Patch all.cpk (1,405 .kbd + in-CPK textures) and loose files in USRDIR/data/."""
    usrdir_data = out_root / "PSP_GAME" / "USRDIR" / "data"
    cpk_path = usrdir_data / "all.cpk"
    if not cpk_path.exists():
        print(f"[ERROR] all.cpk not found at: {cpk_path}")
        sys.exit(1)

    if WORK_CPK.exists():
        shutil.rmtree(WORK_CPK)
    WORK_CPK.mkdir(parents=True)

    persistent_cpk = BASE_DIR / "unpacked_cpk"
    if persistent_cpk.exists() and any(persistent_cpk.iterdir()):
        print(f"[2/5] Copying cached unpacked_cpk/ -> work_cpk/ (unpacked_cpk/ tetap aman)...")
        shutil.copytree(persistent_cpk, WORK_CPK, dirs_exist_ok=True)
    else:
        print(f"[2/5] Unpacking all.cpk ({cpk_path.stat().st_size / (1024*1024):.1f} MB) -> unpacked_cpk/ (cache permanen)...")
        persistent_cpk.mkdir(parents=True, exist_ok=True)
        res = subprocess.run([str(yacpk), "-X", "-i", str(cpk_path), "-o", str(persistent_cpk)], check=False)
        if res.returncode != 0:
            print("[ERROR] YACpkTool failed to unpack all.cpk!")
            sys.exit(1)
        shutil.copytree(persistent_cpk, WORK_CPK, dirs_exist_ok=True)

    # Map the 6 non-ASCII Shift-JIS tutorial files by JP/EN byte size (with sorted fallback)
    kbd_dir = WORK_CPK / "script" / "kbd"
    existing_non_ascii_by_size: dict[int, Path] = {}
    existing_non_ascii_sorted: list[Path] = []
    if kbd_dir.exists():
        for p in sorted(kbd_dir.iterdir(), key=lambda x: x.name):
            if p.is_file() and any(ord(c) > 127 for c in p.name):
                existing_non_ascii_by_size[p.stat().st_size] = p
                existing_non_ascii_sorted.append(p)

    print("[3/5] Injecting translated .kbd scripts + UI textures (.tpk/.gim)...")
    kbd_replaced = 0
    tut_idx = 0
    for zname in ["commu_EN_kbd_files.zip", "script_EN_Batch5B_COMPLETE_kbd.zip"]:
        zp = PATCH_DIR / zname
        if not zp.exists():
            print(f"[ERROR] Required patch archive missing: {zp}")
            sys.exit(1)
        with zipfile.ZipFile(zp, "r") as zf:
            members = sorted([m for m in zf.infolist() if not m.is_dir()], key=lambda m: m.filename)
            for member in members:
                if any(ord(c) > 127 for c in member.filename):
                    orig_sz = ORIG_TUT_SIZES[tut_idx]
                    en_sz = EN_TUT_SIZES[tut_idx]
                    target = (
                        existing_non_ascii_by_size.get(orig_sz)
                        or existing_non_ascii_by_size.get(en_sz)
                        or (existing_non_ascii_sorted[tut_idx] if len(existing_non_ascii_sorted) == 6 else None)
                    )
                    tut_idx += 1
                    if target is None:
                        print(f"[WARN] Skipping non-ASCII tutorial file (size={orig_sz}) to prevent YACpkTool error.")
                        continue
                else:
                    target = WORK_CPK / member.filename
                    target.parent.mkdir(parents=True, exist_ok=True)
                with zf.open(member) as src, open(target, "wb") as dst:
                    shutil.copyfileobj(src, dst)
                kbd_replaced += 1

    tex_cpk_count = 0
    tex_loose_count = 0
    tex_zip = PATCH_DIR / "textures_EN_patch.zip"
    if tex_zip.exists():
        with zipfile.ZipFile(tex_zip, "r") as zf:
            for member in sorted([m for m in zf.infolist() if not m.is_dir()], key=lambda m: m.filename):
                rel = member.filename.replace("\\", "/").lstrip("/")
                data_bytes = zf.read(member)
                loose_target = usrdir_data / rel
                cpk_target = WORK_CPK / rel

                written_any = False
                if loose_target.exists() or rel.startswith(("hata/", "yamanaka/", "isozaki/", "etc/")):
                    loose_target.parent.mkdir(parents=True, exist_ok=True)
                    loose_target.write_bytes(data_bytes)
                    tex_loose_count += 1
                    written_any = True
                if cpk_target.exists() or not written_any:
                    cpk_target.parent.mkdir(parents=True, exist_ok=True)
                    cpk_target.write_bytes(data_bytes)
                    tex_cpk_count += 1

    print(f"[OK] .kbd scripts patched: {kbd_replaced} | UI textures: {tex_cpk_count} in all.cpk + {tex_loose_count} loose")

    print("[4/5] Repacking all.cpk (2048-byte alignment)...")
    cpk_path.unlink()
    res = subprocess.run(
        [str(yacpk), "-P", "-i", str(WORK_CPK), "-o", str(cpk_path), "--align", "2048"],
        check=False,
    )
    if res.returncode != 0 or not cpk_path.exists():
        print("[ERROR] YACpkTool failed to repack all.cpk!")
        sys.exit(1)
    print(f"[OK] Repacked all.cpk ({cpk_path.stat().st_size / (1024*1024):.1f} MB)")

    for fn in ["message.csv", "data_msg_txt.dat", "data_msg_id.dat"]:
        src = PATCH_DIR / fn
        if not src.exists():
            print(f"[ERROR] Required text file missing: {src}")
            sys.exit(1)
        shutil.copy2(src, usrdir_data / fn)
    print("[OK] Copied message.csv, data_msg_txt.dat, and data_msg_id.dat.")

    return kbd_replaced, tex_cpk_count, tex_loose_count


def backup_existing_patched_videos(src_root: Path, out_root: Path) -> int:
    """Auto-save already-subtitled .pmf cutscenes from output_iso/ into cached_videos_en/ before cleaning output_iso/."""
    src_mov = src_root / "PSP_GAME" / "USRDIR" / "data" / "movie"
    out_mov = out_root / "PSP_GAME" / "USRDIR" / "data" / "movie"
    if not out_mov.is_dir():
        return 0
    saved = 0
    for pmf_name in TARGET_PMFS:
        out_f = out_mov / pmf_name
        src_f = src_mov / pmf_name
        cache_f = CACHED_VIDEOS_DIR / pmf_name
        if not out_f.exists() or cache_f.exists():
            continue
        # If size differs from original JP .pmf, it is already an English-subtitled video
        if not src_f.exists() or out_f.stat().st_size != src_f.stat().st_size:
            CACHED_VIDEOS_DIR.mkdir(parents=True, exist_ok=True)
            shutil.copy2(out_f, cache_f)
            saved += 1
    if saved:
        print(f"[CACHE] Saved {saved} existing subtitled .pmf video(s) into cached_videos_en/ (won't re-encode).")
    return saved


def restore_cached_videos(out_root: Path) -> int:
    """Instantly copy already-subtitled .pmf videos from cached_videos_en/ into output_iso/."""
    movie_dir = out_root / "PSP_GAME" / "USRDIR" / "data" / "movie"
    if not movie_dir.is_dir() or not CACHED_VIDEOS_DIR.is_dir():
        return 0
    restored = 0
    for pmf_name in TARGET_PMFS:
        cache_f = CACHED_VIDEOS_DIR / pmf_name
        if cache_f.exists():
            shutil.copy2(cache_f, movie_dir / pmf_name)
            restored += 1
    if restored:
        print(f"[5/5] Restored {restored}/{len(TARGET_PMFS)} subtitled .pmf video(s) from cached_videos_en/ (instant, no re-encode!).")
    return restored


def patch_videos(out_root: Path, ffmpeg_path: Path | None, bitrate: str, font_size: int, force_video: bool = False) -> int:
    """Hardsub & remux .pmf cutscenes, reusing cached_videos_en/ whenever available."""
    movie_dir = out_root / "PSP_GAME" / "USRDIR" / "data" / "movie"
    if not movie_dir.is_dir():
        print(f"[WARN] movie/ directory not found at {movie_dir}, skipping video patch.")
        return 0

    print(f"[5/5] Patching .pmf cutscene videos (bitrate={bitrate}, font={font_size})...")
    patched = 0
    need_ffmpeg = []
    for pmf_name in TARGET_PMFS:
        cache_f = CACHED_VIDEOS_DIR / pmf_name
        if not force_video and cache_f.exists():
            shutil.copy2(cache_f, movie_dir / pmf_name)
            sz_mb = cache_f.stat().st_size / (1024 * 1024)
            print(f"  [CACHED] {pmf_name} ({sz_mb:.2f} MB) copied from cached_videos_en/ (skipped re-encode)")
            patched += 1
        else:
            need_ffmpeg.append(pmf_name)

    if not need_ffmpeg:
        return patched

    if not ffmpeg_path:
        print("[WARN] ffmpeg not found in tools/ or PATH!")
        print("       Remaining video .pmf patching skipped (text, UI textures, & PARAM.SFO still succeeded).")
        print("       Place ffmpeg.exe in tools/ and run again with --only-video.")
        return patched

    sys.path.insert(0, str(TOOLS_DIR))
    import pmf_sub_muxer  # noqa: E402
    CACHED_VIDEOS_DIR.mkdir(parents=True, exist_ok=True)

    for pmf_name in need_ffmpeg:
        pmf_file = movie_dir / pmf_name
        srt_file = SUB_DIR / (Path(pmf_name).stem + ".srt")
        if not pmf_file.exists():
            print(f"  [SKIP] {pmf_name} not found in movie/")
            continue
        if not srt_file.exists():
            print(f"  [SKIP] Subtitle {srt_file.name} not found")
            continue

        tmp_out = movie_dir / (pmf_name + ".tmp_en")
        print(f"  -> Processing {pmf_name} + {srt_file.name} ...")
        frames, auds, sz = pmf_sub_muxer.remux_pmf(
            str(pmf_file),
            str(srt_file),
            str(tmp_out),
            bitrate=bitrate,
            font_size=font_size,
            ffmpeg_bin=str(ffmpeg_path),
        )
        tmp_out.replace(pmf_file)
        shutil.copy2(pmf_file, CACHED_VIDEOS_DIR / pmf_name)
        print(f"     [OK] {pmf_name} ({sz / (1024*1024):.2f} MB, {frames} frames, {auds} ATRAC3+ packets) [saved to cache]")
        patched += 1
    return patched

def main():
    ap = argparse.ArgumentParser(
        description="Unchained Blades Exxiv (PSP) - All-in-One English ISO Patcher"
    )
    ap.add_argument("--skip-video", action="store_true", help="Skip .pmf video hardsubbing & remuxing")
    ap.add_argument("--only-video", action="store_true", help="Only re-patch .pmf videos in output_iso/")
    ap.add_argument("--force-video", action="store_true", help="Force re-encoding .pmf videos even if cached")
    ap.add_argument("--bitrate", default="768k", help="PMF video bitrate (default: 768k)")
    ap.add_argument("--font-size", type=int, default=18, help="Subtitle font size (default: 18)")
    ap.add_argument("--keep-work", action="store_true", help="Keep temporary _work_unpacked_cpk/ folder")
    ap.add_argument("--build-iso", action="store_true", default=True, help="Build playable .iso from output_iso/ in pure Python (ON by default in v0.2.18)")
    ap.add_argument("--no-iso", action="store_true", help="Skip building .iso file")
    ap.add_argument("--iso-out", default="Unchained_Blades_Exxiv_EN.iso", help="Output .iso filename")
    args = ap.parse_args()

    print("=" * 72)
    print("  Unchained Blades Exxiv (PSP) — ALL-IN-ONE English ISO Patcher [v1.0.2]")
    print("=" * 72)

    ffmpeg_path = find_tool(["ffmpeg.exe", "ffmpeg"])

    if args.only_video:
        out_root = find_iso_root(OUTPUT_ISO_DIR)
        src_root = find_iso_root(INPUT_ISO_DIR)
        if not out_root:
            print("[ERROR] output_iso/PSP_GAME not found. Run a full patch first!")
            sys.exit(1)
        # Always restore clean original .pmf files from input_iso/ first to prevent double hardsubs!
        if src_root:
            src_mov = src_root / "PSP_GAME" / "USRDIR" / "data" / "movie"
            dst_mov = out_root / "PSP_GAME" / "USRDIR" / "data" / "movie"
            for pmf_name in TARGET_PMFS:
                if (src_mov / pmf_name).exists():
                    shutil.copy2(src_mov / pmf_name, dst_mov / pmf_name)
            print("[OK] Restored clean original .pmf files from input_iso/ (prevents double subtitles).")
        vid_cnt = patch_videos(out_root, ffmpeg_path, args.bitrate, args.font_size, force_video=True)
        print(f"\n[DONE] Patched {vid_cnt} .pmf video(s) in output_iso/.")
        return

    src_root = find_iso_root(INPUT_ISO_DIR)
    if not src_root:
        print("[ERROR] Extracted Japanese ISO contents not found in input_iso/!")
        print("  How to extract the Japanese ISO:")
        print("  1. Open your clean Japanese ISO (NPJH-50648) with 7-Zip / WinRAR / UMDGen.")
        print("  2. Extract ALL contents (UMD_DATA.BIN and PSP_GAME/) into:")
        print(f"     {INPUT_ISO_DIR}")
        sys.exit(1)

    yacpk = find_tool(["YACpkTool.exe", "YACpkTool"])
    if not yacpk:
        print("[ERROR] YACpkTool.exe not found in tools/!")
        print("  -> Run DOWNLOAD_TOOLS.bat or download from:")
        print("     https://github.com/Brolijah/YACpkTool/releases")
        sys.exit(1)

    print(f"[OK] Input ISO   : {src_root}")
    print(f"[OK] YACpkTool   : {yacpk}")
    print(f"[OK] ffmpeg      : {ffmpeg_path if ffmpeg_path else 'NOT FOUND (videos will be skipped)'}")

    if not args.force_video:
        backup_existing_patched_videos(src_root, OUTPUT_ISO_DIR)
    copy_iso_tree(src_root, OUTPUT_ISO_DIR)
    patch_param_sfo(OUTPUT_ISO_DIR)
    eboot_ok, icon_ok, ch_cnt, pre_cnt = patch_extra_assets(OUTPUT_ISO_DIR)
    kbd_cnt, tex_cpk, tex_loose = patch_cpk_and_data(OUTPUT_ISO_DIR, yacpk)

    vid_cnt = 0
    if args.skip_video and not args.force_video:
        vid_cnt = restore_cached_videos(OUTPUT_ISO_DIR)
        if vid_cnt == 0:
            print("[5/5] Video .pmf patching skipped (--skip-video; no cached videos yet).")
    else:
        vid_cnt = patch_videos(OUTPUT_ISO_DIR, ffmpeg_path, args.bitrate, args.font_size, force_video=args.force_video)

    if not args.keep_work and WORK_CPK.exists():
        shutil.rmtree(WORK_CPK)

    print("\n" + "=" * 72)
    print("  ALL PATCHES APPLIED! Patched ISO folder:")
    print(f"  {OUTPUT_ISO_DIR}")
    print("=" * 72)
    print(f"  - .kbd Scripts (commu+story) : {kbd_cnt} files")
    print("  - Loose Text (CSV/DAT)       : message.csv, data_msg_txt.dat, data_msg_id.dat")
    print(f"  - UI Textures                : {tex_cpk} (in all.cpk) + {tex_loose} (loose hata/director)")
    print("  - PSP Metadata               : PARAM.SFO (Unchained Blades Exxiv)")
    print(f"  - Cutscene .PMF Videos       : {vid_cnt} / {len(TARGET_PMFS)} files")

    if args.build_iso and not args.no_iso:
        sys.path.insert(0, str(TOOLS_DIR))
        import build_psp_iso
        iso_path = BASE_DIR / args.iso_out
        print(f"\n[ISO] Building {iso_path.name} from {OUTPUT_ISO_DIR.name}/ ...")
        sz, ndirs, nfiles = build_psp_iso.build_psp_iso(OUTPUT_ISO_DIR, iso_path)
        print(f"[OK] Playable ISO built: {iso_path} ({sz / (1024*1024):.2f} MB, {ndirs} dirs, {nfiles} files)")
    else:
        print("-" * 72)
        print("Next step: Run RUN_BUILD_ISO.bat (or pass --build-iso) to generate")
        print("Unchained_Blades_Exxiv_EN.iso directly in pure Python!")

    print("\nIMPORTANT (PPSSPP / PSP):")
    print("  Disable or delete Data Install (INSDIR/ALL.DNS) so the game does not")
    print("  load cached Japanese text instead of the patched ISO files.")


if __name__ == "__main__":
    main()