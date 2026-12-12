#!/usr/bin/env python3
"""
Unchained Blades Exxiv - PSP .PMF (PSMF0015/0014) Subtitle Hardsub & Remuxer (v1.0.2)
Real PSP Hardware (sceMpeg Media Engine) & PPSSPP Compatible!
Requires: Python 3.8+ and ffmpeg on PATH (or passed via --ffmpeg).

Workflow:
  1. Demuxes original .pmf -> raw .h264 video + original 0xBD ATRAC3+ audio PES packets (lossless)
  2. Burns .srt/.ass subtitles (or re-encodes when --subtitle is omitted) via ffmpeg:
     PSP Main@L2.1, 480x272, 29.97fps, weightp=0, bf=0, refs=1, repeat-headers=1, aud=1, no-info=1
  3. Strips non-Sony SEI NALs, normalizes 4-byte Annex-B start codes, places 0xBB+0xBF init PES
     strictly in Sector 0 (0x800), and remuxes into a valid 2048-byte-aligned PSMF .pmf.
"""

import argparse
import os
import struct
import subprocess
import tempfile

SECTOR_SIZE = 2048
FRAME_TICKS = 3003  # 90000 / (30000/1001)


def parse_pts(pes_header: bytes):
    """Extract 33-bit PTS from PES optional header if present, else None."""
    if len(pes_header) < 9:
        return None
    flags = pes_header[7]
    if not (flags & 0x80) or len(pes_header) < 14:
        return None
    b = pes_header[9:14]
    pts = (
        ((b[0] & 0x0E) << 29)
        | (b[1] << 22)
        | ((b[2] & 0xFE) << 14)
        | (b[3] << 7)
        | (b[4] >> 1)
    )
    return pts


def encode_pts(pts: int, prefix_bits: int = 0x20) -> bytes:
    """Encode 33-bit PTS/DTS into 5-byte PES timestamp field."""
    pts &= 0x1FFFFFFFF
    b0 = prefix_bits | 0x01 | (((pts >> 30) & 0x07) << 1)
    b1 = (pts >> 22) & 0xFF
    b2 = 0x01 | (((pts >> 15) & 0x7F) << 1)
    b3 = (pts >> 7) & 0xFF
    b4 = 0x01 | ((pts & 0x7F) << 1)
    return bytes([b0, b1, b2, b3, b4])


def make_pack_header(scr_ticks: int) -> bytes:
    """Build 14-byte MPEG-2 Program Stream pack header."""
    scr = scr_ticks & 0x1FFFFFFFF
    b4 = 0x44 | (((scr >> 30) & 0x07) << 3) | ((scr >> 28) & 0x03)
    b5 = (scr >> 20) & 0xFF
    b6 = 0x04 | (((scr >> 15) & 0x1F) << 3) | ((scr >> 13) & 0x03)
    b7 = (scr >> 5) & 0xFF
    b8 = 0x04 | ((scr & 0x1F) << 3)
    b9 = 0x01
    mux_rate = 0x006270
    b10 = (mux_rate >> 14) & 0xFF
    b11 = (mux_rate >> 6) & 0xFF
    b12 = ((mux_rate & 0x3F) << 2) | 0x03
    b13 = 0xF8
    return b"\x00\x00\x01\xba" + bytes([b4, b5, b6, b7, b8, b9, b10, b11, b12, b13])


def make_pes_packet(sid: int, payload: bytes, pts, pad_to: int, include_dts: bool = False) -> bytes:
    """Build a PES packet padded to `pad_to` bytes using 0xBE padding stream if needed."""
    if pts is not None:
        if include_dts:
            # PTS + DTS (both equal when bf=0, matches Sony UMD Stream Composer 0xE0 video packets)
            opt_hdr = bytes([0x80, 0xC0, 0x0A]) + encode_pts(pts, 0x30) + encode_pts(pts, 0x10)
        else:
            opt_hdr = bytes([0x80, 0x80, 0x05]) + encode_pts(pts, 0x20)
    else:
        opt_hdr = bytes([0x80, 0x00, 0x00])

    pes_len = len(opt_hdr) + len(payload)
    pes = b"\x00\x00\x01" + bytes([sid]) + struct.pack(">H", pes_len) + opt_hdr + payload

    rem = pad_to - len(pes)
    if rem < 0:
        raise ValueError(f"PES overflow: {len(pes)} > {pad_to}")
    if rem >= 6:
        pad_len = rem - 6
        pes += b"\x00\x00\x01\xbe" + struct.pack(">H", pad_len) + (b"\xff" * pad_len)
    elif rem > 0:
        if pts is not None:
            if include_dts:
                opt_hdr = (
                    bytes([0x80, 0xC0, 0x0A + rem])
                    + encode_pts(pts, 0x30)
                    + encode_pts(pts, 0x10)
                    + (b"\xff" * rem)
                )
            else:
                opt_hdr = bytes([0x80, 0x80, 0x05 + rem]) + encode_pts(pts, 0x20) + (b"\xff" * rem)
        else:
            opt_hdr = bytes([0x80, 0x00, rem]) + (b"\xff" * rem)
        pes_len = len(opt_hdr) + len(payload)
        pes = b"\x00\x00\x01" + bytes([sid]) + struct.pack(">H", pes_len) + opt_hdr + payload
    return pes


def demux_pmf(pmf_path: str):
    """Demux PSMF file into header, start_pts, init_pes (0xbb+0xbf), raw h264, and audio PES packets."""
    with open(pmf_path, "rb") as f:
        data = f.read()

    if data[:4] != b"PSMF":
        raise ValueError(f"Not a valid PSMF file: {pmf_path}")

    stream_off = struct.unpack(">I", data[8:12])[0]
    header = bytearray(data[:stream_off])
    # PSMF0015 stores 48-bit (6-byte) big-endian start PTS at 0x54..0x5A
    start_pts = int.from_bytes(header[0x54:0x5A], "big") or 90000

    init_pes = b""
    video_chunks = []
    audio_packets = []  # list of (sort_pts, write_pts_or_None, seq_idx, raw_audio_payload)
    last_audio_pts = start_pts

    pos = stream_off
    n = len(data)
    while pos + SECTOR_SIZE <= n:
        sec = data[pos : pos + SECTOR_SIZE]
        if sec[:4] != b"\x00\x00\x01\xba":
            pos += SECTOR_SIZE
            continue
        p = 14 + (sec[13] & 0x07)
        sector_init = b""
        while p + 6 <= SECTOR_SIZE:
            if sec[p : p + 3] != b"\x00\x00\x01":
                break
            sid = sec[p + 3]
            plen = struct.unpack(">H", sec[p + 4 : p + 6])[0]
            end = p + 6 + plen
            if end > SECTOR_SIZE:
                break
            if sid in (0xBB, 0xBF) and not init_pes:
                sector_init += sec[p:end]
            elif sid == 0xE0:
                hdr_len = sec[p + 8]
                payload = sec[p + 9 + hdr_len : end]
                video_chunks.append(payload)
            elif sid == 0xBD:
                pts = parse_pts(sec[p : p + 14])
                if pts is not None:
                    last_audio_pts = pts
                hdr_len = sec[p + 8]
                payload = sec[p + 9 + hdr_len : end]
                audio_packets.append((last_audio_pts, pts, len(audio_packets), payload))
            p = end
        if sector_init and not init_pes:
            init_pes = sector_init
        pos += SECTOR_SIZE

    return header, start_pts, init_pes, b"".join(video_chunks), audio_packets


def split_h264_access_units(h264_bytes: bytes):
    """Split Annex B H.264 stream into per-frame access units, stripping SEI (type 6) and normalizing 4-byte start codes."""
    nals = []
    i = 0
    n = len(h264_bytes)
    starts = []
    while i < n - 3:
        if h264_bytes[i] == 0 and h264_bytes[i + 1] == 0:
            if h264_bytes[i + 2] == 1:
                starts.append((i, 3))
                i += 3
                continue
            elif i < n - 4 and h264_bytes[i + 2] == 0 and h264_bytes[i + 3] == 1:
                starts.append((i, 4))
                i += 4
                continue
        i += 1

    for idx, (s, sc_len) in enumerate(starts):
        e = starts[idx + 1][0] if idx + 1 < len(starts) else n
        nal_body = h264_bytes[s + sc_len : e]
        if not nal_body:
            continue
        nal_type = nal_body[0] & 0x1F
        # Strip SEI (type 6, e.g. x264 info banner) for clean real-PSP sceMpeg hardware decoding
        if nal_type == 6:
            continue
        # Normalize to 4-byte Annex-B start code (00 00 00 01)
        nals.append((nal_type, b"\x00\x00\x00\x01" + nal_body))

    aus = []
    cur = []
    has_slice = False
    for nal_type, nal_data in nals:
        if nal_type == 9 and cur:
            aus.append(b"".join(cur))
            cur = [nal_data]
            has_slice = False
        elif nal_type in (7, 8) and has_slice:
            aus.append(b"".join(cur))
            cur = [nal_data]
            has_slice = False
        elif nal_type in (1, 5):
            if has_slice:
                aus.append(b"".join(cur))
                cur = [nal_data]
            else:
                cur.append(nal_data)
                has_slice = True
        else:
            cur.append(nal_data)
    if cur:
        aus.append(b"".join(cur))
    return aus


def remux_pmf(
    orig_pmf: str,
    srt_path: str | None,
    out_pmf: str,
    bitrate: str = "768k",
    font_size: int = 18,
    ffmpeg_bin: str = "ffmpeg",
):
    header, start_pts, init_pes, orig_h264, audio_packets = demux_pmf(orig_pmf)

    with tempfile.TemporaryDirectory() as tmpdir:
        raw_h264 = os.path.join(tmpdir, "orig.h264")
        sub_h264 = os.path.join(tmpdir, "subbed.h264")
        with open(raw_h264, "wb") as f:
            f.write(orig_h264)

        cmd = [
            ffmpeg_bin,
            "-y",
            "-r",
            "30000/1001",
            "-i",
            raw_h264,
        ]
        if srt_path:
            srt_esc = os.path.abspath(srt_path).replace("\\", "/").replace(":", "\\:")
            vf = (
                f"subtitles='{srt_esc}':force_style='FontName=Arial,FontSize={font_size},"
                f"PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BackColour=&H80000000,"
                f"BorderStyle=1,Outline=2,Shadow=1,MarginV=14'"
            )
            cmd += ["-vf", vf]

        # Real PSP Hardware Media Engine (sceMpeg) compliant H.264 Main@L2.1:
        # CRITICAL: weightp=0 (real PSP ME fails with black screen on weightp=1/2!),
        # bframes=0, ref=1, 8x8dct=0, b-pyramid=none, repeat-headers=1, aud=1, no-info=1, slices=1
        x264_params = (
            "weightp=0:b-pyramid=none:8x8dct=0:cabac=1:ref=1:"
            "keyint=30:min-keyint=30:scenecut=0:repeat-headers=1:"
            "aud=1:annexb=1:no-info=1:slices=1:sliced-threads=0:"
            "vbv-maxrate=1500:vbv-bufsize=1500"
        )
        cmd += [
            "-c:v",
            "libx264",
            "-profile:v",
            "main",
            "-level",
            "2.1",
            "-pix_fmt",
            "yuv420p",
            "-refs",
            "1",
            "-bf",
            "0",
            "-g",
            "30",
            "-b:v",
            bitrate,
            "-maxrate",
            "1500k",
            "-bufsize",
            "1500k",
            "-x264-params",
            x264_params,
            "-an",
            "-f",
            "h264",
            sub_h264,
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"ffmpeg failed:\n{res.stderr}")

        with open(sub_h264, "rb") as f:
            new_h264 = f.read()

    aus = split_h264_access_units(new_h264)

    events = []
    for idx, au in enumerate(aus):
        pts = start_pts + idx * FRAME_TICKS
        events.append((pts, 0, idx, pts, au))
    for sort_pts, write_pts, seq_idx, apayload in audio_packets:
        events.append((sort_pts, 1, seq_idx, write_pts, apayload))
    events.sort(key=lambda x: (x[0], x[1], x[2]))

    sectors = []
    # Guarantee 0xBB + 0xBF Sony PSMF init packet is ALWAYS in Sector 0 (0x800)!
    # If the very first event is audio (whose payload may fill a full sector), emit a dedicated
    # Sector 0 carrying init_pes + 0xBE padding so audio never overflows and init_pes is always at 0x800.
    init_emitted = False
    if init_pes and events and events[0][1] == 1:
        pack_hdr = make_pack_header(events[0][0])
        rem = SECTOR_SIZE - len(pack_hdr) - len(init_pes)
        if rem >= 6:
            pad_len = rem - 6
            pad = b"\x00\x00\x01\xbe" + struct.pack(">H", pad_len) + (b"\xff" * pad_len)
        else:
            pad = b"\x00" * rem
        sectors.append(pack_hdr + init_pes + pad)
        init_emitted = True

    for sort_pts, kind, _seq, write_pts, payload in events:
        if kind == 1:
            pack_hdr = make_pack_header(sort_pts)
            avail = SECTOR_SIZE - len(pack_hdr)
            pes = make_pes_packet(0xBD, payload, write_pts, avail, include_dts=False)
            sectors.append(pack_hdr + pes)
        else:
            offset = 0
            first_chunk = True
            while offset < len(payload):
                pack_hdr = make_pack_header(sort_pts)
                prefix = init_pes if (init_pes and not init_emitted) else b""
                init_emitted = True
                avail = SECTOR_SIZE - len(pack_hdr) - len(prefix)
                # 19 bytes when PTS+DTS (9 + 10), 9 bytes when neither
                pes_hdr_len = 19 if first_chunk else 9
                max_data = avail - pes_hdr_len
                chunk = payload[offset : offset + max_data]
                pes = make_pes_packet(
                    0xE0,
                    chunk,
                    write_pts if first_chunk else None,
                    avail,
                    include_dts=first_chunk,
                )
                sectors.append(pack_hdr + prefix + pes)
                offset += len(chunk)
                first_chunk = False

    stream_bytes = b"".join(sectors)
    # Update PSMF0015 stream size (4 bytes at 0x0C) and 48-bit end PTS (6 bytes at 0x5A and 0x74)
    struct.pack_into(">I", header, 0x0C, len(stream_bytes))
    end_pts = start_pts + len(aus) * FRAME_TICKS
    end_pts_6 = end_pts.to_bytes(6, "big")
    header[0x5A:0x60] = end_pts_6
    header[0x74:0x7A] = end_pts_6

    with open(out_pmf, "wb") as f:
        f.write(header)
        f.write(stream_bytes)

    return len(aus), len(audio_packets), len(header) + len(stream_bytes)


def main():
    ap = argparse.ArgumentParser(description="Hardsub & remux PSP .PMF cutscene (Real PSP & PPSSPP compliant)")
    ap.add_argument("input_pmf", help="Path to original .pmf")
    ap.add_argument("subtitle", nargs="?", default=None, help="Optional path to .srt or .ass subtitle file")
    ap.add_argument("output_pmf", help="Path to output .pmf")
    ap.add_argument("--bitrate", default="768k", help="Video bitrate (default: 768k)")
    ap.add_argument("--font-size", type=int, default=18, help="Subtitle font size (default: 18)")
    ap.add_argument("--ffmpeg", default="ffmpeg", help="Path to ffmpeg executable")
    args = ap.parse_args()

    frames, auds, size = remux_pmf(
        args.input_pmf, args.subtitle, args.output_pmf, args.bitrate, args.font_size, args.ffmpeg
    )
    print(f"Done: {args.output_pmf} ({size:,} bytes, {frames} video frames, {auds} audio packets)")


if __name__ == "__main__":
    main()
