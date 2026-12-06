#!/usr/bin/env python3
"""
Unchained Blades Exxiv (PSP / NPJH-50648) — Decrypted EBOOT.BIN Text Patcher
Patches speaker nameplates, save-screen chapter titles, and battle/chest prompts
in-place inside a decrypted ELF EBOOT.BIN (dumped via PPSSPP).
"""

import sys
from pathlib import Path


# MIPS VWF (Variable Width Font) patch in advance_cursor_x (vaddr 0x039B08, file offset 0x039BA8):
# Original: 0x04E00007  bltz $a3, 0x039B28  (only uses ytfnt proportional advance if fixed_width < 0)
# Patched : 0x10000007  b    0x039B28       (always uses ytfnt proportional advance_64 >> 6)
VWF_FILE_OFFSET = 0x039BA8
VWF_ORIG_WORD = 0x04E00007
VWF_PATCH_WORD = 0x10000007

REPLACEMENTS = {
    0x2437C0: "Ryuga",
    0x2437D0: "Sofia",
    0x2437E0: "Hilda",
    0x2437EC: "Diane",
    0x2437FC: "Zieg",
    0x243808: "Mint",
    0x243814: "Emil",
    0x243820: "Reisled",
    0x2438D8: "Belial",
    0x2438E8: "Shax",
    0x2438F8: "Zagan",
    0x243904: "Astaroth",
    0x243914: "Vepar",
    0x243924: "Archangel Zodias",
    0x243940: "Deatholx",
    0x24395C: "Dark Knight",
    0x243968: "Goddess Clunea",
    0x243984: "Divine Envoy",
    0x243994: "Goriki",
    0x2439A4: "Nils",
    0x2439B0: "Orie",
    0x2439BC: "Sara",
    0x2439C4: "Giorgio",
    0x2439D4: "Jeremiah",
    0x2439E4: "Pia",
    0x2439EC: "Parents' Souls",
    0x2439FC: "????",
    0x243A0C: "Traveler",
    0x243A1C: "Girl",
    0x243A24: "Dragon Warrior",
    0x243A40: "Burly Man",
    0x243A50: "Girl",
    0x243A60: "Boy",
    0x243A68: "Young Man",
    0x243A74: "Fallen Zodias",
    0x243A90: "???",
    0x243A9C: "Angel",
    0x243AA4: "Young Woman",
    0x243AB0: "Mother",
    0x243EC0: "Enemy:",
    0x243ED0: "Ally:",
    0x243EDC: "Royal Knights %d",
    0x24A210: "Abyss Gate",
    0x24A224: "Infinite Ark",
    0x24A238: "Dim. Rift",
    0x24A248: "Nepeta Oasis",
    0x24A260: "Roselle",
    0x24A270: "%d:%02d:%02d",
    0x24A288: "Prologue: Light & Darkness\nLoc:%s\nTime:%s",
    0x24A2BC: "Ch.1: Ring of Destiny\nLoc:%s\nTime:%s",
    0x24A30C: "Ch.2: The Earnest Wish\nLoc:%s\nTime:%s",
    0x24A358: "Ch.3: Crossed Blades\nLoc:%s\nTime:%s",
    0x24A3A0: "Ch.4: Twisted Feelings\nLoc:%s\nTime:%s",
    0x24A3E0: "Ch.5: Stirring Darkness\nLoc:%s\nTime:%s",
    0x24A41C: "Ch.6: A Perishing World\nLoc:%s\nTime:%s",
    0x24A45C: "Ch.7: Bonds to the Future\nLoc:%s\nTime:%s",
    0x24A498: "Game Clear\nLoc:%s\nTime:%s",
    0x24A4CC: "Delete data and continue saving?",
    0x24A504: "Yes",
    0x24A524: "No",
    0x24385C: "Found <g>~<w> x<g>n<w> inside the chest!",
    0x2438A0: "Found <g>~<w> inside the chest!",
    0x24433C: "%s's Charisma\nfully recovered.",
    0x244370: "%s's Charisma\ngreatly recovered.",
    0x2443A8: "%s's Charisma\nrecovered a lot.",
    0x2443E0: "%s's Charisma\nrecovered.",
    0x244410: "%s's Charisma\nrecovered slightly.",
    0x244444: "%s received a\nBrave Jewel.",
    0x244478: "%s didn't seem\nsatisfied with that.",
    0x2444B8: "%s's Charisma fully recovered.",
    0x2444E8: "%s's Charisma greatly recovered.",
    0x244520: "%s's Charisma recovered a lot.",
    0x244558: "%s's Charisma recovered.",
    0x244588: "%s's Charisma recovered slightly.",
    0x2445BC: "%s received a Brave Jewel.",
    0x2445F0: "%s didn't seem satisfied with that.",
}


def patch_eboot(in_path: Path, out_path: Path) -> int:
    eb = bytearray(in_path.read_bytes())
    if eb[:4] != b"\x7fELF":
        raise ValueError("Input EBOOT.BIN is still encrypted (~PSP). Dump decrypted EBOOT.BIN from PPSSPP first.")
    import struct
    cur_word = struct.unpack_from("<I", eb, VWF_FILE_OFFSET)[0]
    if cur_word == VWF_ORIG_WORD:
        struct.pack_into("<I", eb, VWF_FILE_OFFSET, VWF_PATCH_WORD)
        print("[VWF] Patched 0x039B08 (file 0x039BA8): bltz $a3 -> b 0x039B28 (Proportional VWF ENABLED!)")
    elif cur_word == VWF_PATCH_WORD:
        print("[VWF] Proportional VWF patch already applied.")
    else:
        raise ValueError(f"Unexpected instruction at 0x{VWF_FILE_OFFSET:X}: 0x{cur_word:08X}")

    # NPC Nameplate VWF-Aware X-Centering Patch (vaddr 0x05CF3C..0x05CF74, 0 PRX reloc collisions)
    # Formula: offset = (13 - strlen) * 4 + 4 * count(c in {'i','I','j','J','l','L'})
    np_file_off = 0x05CF3C + 0xA0  # 0x05CFDC
    if struct.unpack_from("<I", eb, np_file_off)[0] == 0x3C035555:  # lui v1, 0x5555
        npc_words = {
            0x00: 0x2403000D,  # addiu v1, zero, 13
            0x04: 0x00621023,  # subu  v0, v1, v0
            0x08: 0x00028080,  # sll   s0, v0, 2
            0x0C: 0x34095800,  # ori   t1, zero, 0x5800 (bitmask for i/I/j/J/l/L)
            0x10: 0x27A50008,  # addiu a1, sp, 8
            # +0x14 (0x05CF50) untouched (relocated: addiu a0, s2, 13516)
            0x18: 0x90A30000,  # lbu   v1, 0(a1)
            0x1C: 0x00695006,  # srlv  t2, t1, v1
            0x20: 0x314A0004,  # andi  t2, t2, 4
            0x24: 0x020A8021,  # addu  s0, s0, t2
            0x28: 0x1460FFFB,  # bne   v1, zero, -5 (loop to +0x18)
            0x2C: 0x24A50001,  # addiu a1, a1, 1
            # +0x30 (0x05CF6C) & +0x34 (0x05CF70) untouched
            0x38: 0x27A50008,  # addiu a1, sp, 8 (restore delay slot)
        }
        for rel_off, word in npc_words.items():
            struct.pack_into("<I", eb, np_file_off + rel_off, word)
        print("[NAMEPLATE] Patched 0x05CF3C: VWF-aware EN NPC nameplate centering!")

    # Party Nameplate X-Centering Patch (vaddr 0x05CB60, file 0x05CC00): (15 - strlen) * 4
    pt_file_off = 0x05CB60 + 0xA0
    if struct.unpack_from("<I", eb, pt_file_off)[0] == 0x3C035555:
        struct.pack_into("<I", eb, pt_file_off + 0x00, 0x2403000F)  # addiu v1, zero, 15
        struct.pack_into("<I", eb, pt_file_off + 0x04, 0x00621023)  # subu  v0, v1, v0
        struct.pack_into("<I", eb, pt_file_off + 0x08, 0x00028080)  # sll   s0, v0, 2
        struct.pack_into("<I", eb, pt_file_off + 0x0C, 0x00000000)  # nop
        print("[NAMEPLATE] Patched 0x05CB60: EN party nameplate centering ((15 - strlen) * 4)!")
    patched = 0
    for off, new_s in REPLACEMENTS.items():
        z = eb.find(b"\x00", off)
        nxt = z
        while nxt < len(eb) and eb[nxt] == 0:
            nxt += 1
        max_bytes = nxt - off - 1
        new_b = new_s.encode("utf-8")
        if len(new_b) > max_bytes:
            raise ValueError(f"Overflow at 0x{off:X}: {new_s!r} ({len(new_b)} > {max_bytes})")
        eb[off : off + len(new_b)] = new_b
        eb[off + len(new_b) : nxt] = b"\x00" * (nxt - (off + len(new_b)))
        patched += 1
    out_path.write_bytes(bytes(eb))
    return patched


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python patch_eboot.py <decrypted_EBOOT.BIN> <output_EBOOT.BIN>")
        sys.exit(1)
    n = patch_eboot(Path(sys.argv[1]), Path(sys.argv[2]))
    print(f"[OK] Patched {n} strings in {sys.argv[2]}")
