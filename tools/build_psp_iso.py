#!/usr/bin/env python3
"""
Unchained Blades Exxiv (PSP) - Pure-Python PSP ISO-9660 Builder
Builds a playable PSP .ISO image directly from an extracted ISO directory
(e.g., output_iso/) with zero external ISO tools required.
"""

import argparse
import struct
from datetime import datetime, timezone
from pathlib import Path

SECTOR_SIZE = 2048


def u16_both(val: int) -> bytes:
    return struct.pack("<H", val) + struct.pack(">H", val)


def u32_both(val: int) -> bytes:
    return struct.pack("<I", val) + struct.pack(">I", val)


def pad_sector(data: bytes) -> bytes:
    rem = len(data) % SECTOR_SIZE
    if rem:
        return data + b"\x00" * (SECTOR_SIZE - rem)
    return data


def iso_dir_date(ts: float | None = None) -> bytes:
    dt = datetime.fromtimestamp(ts, timezone.utc) if ts else datetime.now(timezone.utc)
    return bytes([max(0, dt.year - 1900), dt.month, dt.day, dt.hour, dt.minute, dt.second, 0])


def iso_pvd_date(ts: float | None = None) -> bytes:
    dt = datetime.fromtimestamp(ts, timezone.utc) if ts else datetime.now(timezone.utc)
    return dt.strftime("%Y%m%d%H%M%S00").encode("ascii") + b"\x00"


def make_dir_record(name_bytes: bytes, lba: int, size: int, is_dir: bool, date_bytes: bytes) -> bytes:
    rec_len = 33 + len(name_bytes)
    if rec_len % 2 != 0:
        rec_len += 1
    flags = 0x02 if is_dir else 0x00
    rec = bytearray(rec_len)
    rec[0] = rec_len
    rec[1] = 0
    rec[2:10] = u32_both(lba)
    rec[10:18] = u32_both(size)
    rec[18:25] = date_bytes
    rec[25] = flags
    rec[26] = 0
    rec[27] = 0
    rec[28:32] = u16_both(1)
    rec[32] = len(name_bytes)
    rec[33 : 33 + len(name_bytes)] = name_bytes
    return bytes(rec)


class DirNode:
    def __init__(self, path: Path, name: str, parent: "DirNode | None"):
        self.path = path
        self.name = name
        self.parent = parent
        self.subdirs: list[DirNode] = []
        self.files: list[tuple[Path, str, int]] = []
        self.lba: int = 0
        self.size: int = 0
        self.pt_index: int = 0


def scan_tree(root_dir: Path) -> tuple[DirNode, list[DirNode]]:
    """Scan directory tree in BFS order (ISO-9660 Path Table order)."""
    root = DirNode(root_dir, "", None)
    all_dirs: list[DirNode] = []
    queue: list[DirNode] = [root]
    while queue:
        cur = queue.pop(0)
        cur.pt_index = len(all_dirs) + 1
        all_dirs.append(cur)

        SKIP_NAMES = {'.gitkeep', 'TARUH_ISI_EXTRACT_ISO_DISINI.txt', 'Thumbs.db', '.DS_Store'}
        entries = sorted(
            [p for p in cur.path.iterdir() if p.name not in SKIP_NAMES and p.suffix.lower() != '.iso'],
            key=lambda p: p.name.upper()
        )
        for p in entries:
            if p.is_dir():
                child = DirNode(p, p.name, cur)
                cur.subdirs.append(child)
                queue.append(child)
            elif p.is_file():
                cur.files.append((p, p.name, p.stat().st_size))

    return root, all_dirs


def build_dir_extent(node: DirNode, file_lbas: dict[Path, int], date_bytes: bytes) -> bytes:
    """Build 2048-byte-aligned directory extent with sector-boundary safety."""
    parent_node = node.parent if node.parent is not None else node
    records: list[bytes] = [
        make_dir_record(b"\x00", node.lba, node.size, True, date_bytes),
        make_dir_record(b"\x01", parent_node.lba, parent_node.size, True, date_bytes),
    ]

    items: list[tuple[str, bool, int, int]] = []
    for sd in node.subdirs:
        items.append((sd.name, True, sd.lba, sd.size))
    for fp, fname, fsize in node.files:
        items.append((fname, False, file_lbas[fp], fsize))
    items.sort(key=lambda x: x[0].upper())

    for name, is_dir, lba, size in items:
        records.append(make_dir_record(name.encode("utf-8"), lba, size, is_dir, date_bytes))

    out = bytearray()
    for rec in records:
        rem_in_sec = SECTOR_SIZE - (len(out) % SECTOR_SIZE)
        if rem_in_sec < len(rec) and (len(out) % SECTOR_SIZE) != 0:
            out.extend(b"\x00" * rem_in_sec)
        out.extend(rec)

    if len(out) % SECTOR_SIZE != 0:
        out.extend(b"\x00" * (SECTOR_SIZE - (len(out) % SECTOR_SIZE)))
    return bytes(out)


def build_path_table(all_dirs: list[DirNode], big_endian: bool) -> bytes:
    endian = ">" if big_endian else "<"
    out = bytearray()
    for d in all_dirs:
        name_bytes = b"\x00" if d.parent is None else d.name.encode("utf-8")
        parent_idx = 1 if d.parent is None else d.parent.pt_index
        out.append(len(name_bytes))
        out.append(0)
        out.extend(struct.pack(f"{endian}I", d.lba))
        out.extend(struct.pack(f"{endian}H", parent_idx))
        out.extend(name_bytes)
        if len(name_bytes) % 2 != 0:
            out.append(0)
    return bytes(out)


def build_psp_iso(src_dir: Path, out_iso: Path, volume_id: str = "UNCHAINED_EXXIV"):
    if not (src_dir / "PSP_GAME").is_dir():
        raise FileNotFoundError(f"PSP_GAME/ directory not found in: {src_dir}")

    umd_bin = src_dir / "UMD_DATA.BIN"
    if umd_bin.exists():
        try:
            raw_id = umd_bin.read_bytes().split(b"|")[0].decode("ascii", errors="ignore").strip()
            if raw_id:
                volume_id = raw_id.replace("-", "")[:32]
        except Exception:
            pass

    root, all_dirs = scan_tree(src_dir)
    date_bytes = iso_dir_date()
    pvd_date = iso_pvd_date()

    l_pt_dummy = build_path_table(all_dirs, big_endian=False)
    pt_size = len(l_pt_dummy)
    pt_sectors = (pt_size + SECTOR_SIZE - 1) // SECTOR_SIZE

    l_pt_lba = 18
    m_pt_lba = l_pt_lba + pt_sectors
    dirs_start_lba = m_pt_lba + pt_sectors

    dummy_file_lbas: dict[Path, int] = {
        fp: 0 for d in all_dirs for fp, _fn, _fs in d.files
    }

    cur_lba = dirs_start_lba
    for d in all_dirs:
        d.lba = cur_lba
        ext = build_dir_extent(d, dummy_file_lbas, date_bytes)
        d.size = len(ext)
        cur_lba += d.size // SECTOR_SIZE

    files_start_lba = cur_lba

    file_list: list[tuple[Path, int]] = []
    file_lbas: dict[Path, int] = {}
    cur_lba = files_start_lba
    for d in all_dirs:
        for fp, _fn, fsize in d.files:
            file_lbas[fp] = cur_lba
            file_list.append((fp, fsize))
            cur_lba += (fsize + SECTOR_SIZE - 1) // SECTOR_SIZE

    total_sectors = cur_lba

    l_pt = pad_sector(build_path_table(all_dirs, big_endian=False))
    m_pt = pad_sector(build_path_table(all_dirs, big_endian=True))
    dir_extents = [build_dir_extent(d, file_lbas, date_bytes) for d in all_dirs]

    pvd = bytearray(SECTOR_SIZE)
    pvd[0] = 1
    pvd[1:6] = b"CD001"
    pvd[6] = 1
    pvd[8:40] = b"PSP GAME".ljust(32, b" ")
    pvd[40:72] = volume_id.encode("ascii", errors="ignore")[:32].ljust(32, b" ")
    pvd[80:88] = u32_both(total_sectors)
    pvd[120:124] = u16_both(1)
    pvd[124:128] = u16_both(1)
    pvd[128:132] = u16_both(SECTOR_SIZE)
    pvd[132:140] = u32_both(pt_size)
    struct.pack_into("<I", pvd, 140, l_pt_lba)
    struct.pack_into(">I", pvd, 148, m_pt_lba)
    root_rec = make_dir_record(b"\x00", root.lba, root.size, True, date_bytes)
    pvd[156 : 156 + len(root_rec)] = root_rec
    pvd[190:318] = b" ".ljust(128, b" ")
    pvd[318:446] = b" ".ljust(128, b" ")
    pvd[446:574] = b" ".ljust(128, b" ")
    pvd[574:702] = b"PSP GAME".ljust(128, b" ")
    pvd[813:830] = pvd_date
    pvd[830:847] = pvd_date
    pvd[847:864] = b"0000000000000000\x00"
    pvd[864:881] = b"0000000000000000\x00"
    pvd[881] = 1

    vdst = bytearray(SECTOR_SIZE)
    vdst[0] = 0xFF
    vdst[1:6] = b"CD001"
    vdst[6] = 1

    out_iso.parent.mkdir(parents=True, exist_ok=True)
    chunk_size = 4 * 1024 * 1024
    with open(out_iso, "wb") as out:
        out.write(b"\x00" * (16 * SECTOR_SIZE))
        out.write(pvd)
        out.write(vdst)
        out.write(l_pt)
        out.write(m_pt)
        for ext in dir_extents:
            out.write(ext)
        for fp, fsize in file_list:
            if fsize == 0:
                continue
            with open(fp, "rb") as f:
                while True:
                    buf = f.read(chunk_size)
                    if not buf:
                        break
                    out.write(buf)
            rem = fsize % SECTOR_SIZE
            if rem:
                out.write(b"\x00" * (SECTOR_SIZE - rem))

    return out_iso.stat().st_size, len(all_dirs), len(file_list)


def main():
    ap = argparse.ArgumentParser(description="Build a playable PSP .ISO from an extracted ISO directory")
    ap.add_argument("input_dir", nargs="?", default="output_iso", help="Directory containing UMD_DATA.BIN & PSP_GAME/")
    ap.add_argument("output_iso", nargs="?", default="Unchained_Blades_Exxiv_EN.iso", help="Output .ISO filename")
    args = ap.parse_args()

    src = Path(args.input_dir).resolve()
    dst = Path(args.output_iso).resolve()
    print(f"Building PSP ISO from: {src}")
    sz, ndirs, nfiles = build_psp_iso(src, dst)
    print(f"[OK] ISO built: {dst} ({sz / (1024*1024):.2f} MB, {ndirs} dirs, {nfiles} files)")


if __name__ == "__main__":
    main()
