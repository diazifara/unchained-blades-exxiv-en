import shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
YACPK = ROOT / "tools" / "YACpkTool.exe"
DEST = ROOT / "unpacked_cpk"

candidates = [
    ROOT / "input_iso" / "PSP_GAME" / "USRDIR" / "data" / "all.cpk",
    ROOT / "output_iso" / "PSP_GAME" / "USRDIR" / "data" / "all.cpk",
]
cpk = next((p for p in candidates if p.exists()), None)
if cpk is None:
    found = [p for p in ROOT.rglob("all.cpk") if "unpacked_cpk" not in p.parts]
    cpk = found[0] if found else None

if cpk is None:
    print("[ERROR] all.cpk tidak ditemukan! Ekstrak ISO dulu ke input_iso/ atau jalankan patcher.")
    sys.exit(1)

if not YACPK.exists():
    print(f"[ERROR] {YACPK} tidak ditemukan!")
    sys.exit(1)

DEST.mkdir(parents=True, exist_ok=True)
print(f"Membongkar {cpk} -> {DEST} (folder permanen, tidak akan terhapus saat patch ISO)...")
res = subprocess.run([str(YACPK), "-X", "-i", str(cpk), "-o", str(DEST)], check=False)
if res.returncode != 0:
    print("[ERROR] Gagal unpack all.cpk!")
    sys.exit(1)

print(f"\n[OK] Selesai! Semua isi all.cpk tersimpan permanen di: {DEST}")
