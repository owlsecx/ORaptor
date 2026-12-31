from __future__ import annotations

from .readers import boot_file_system
from pathlib import Path
from typing import Any, Dict, List
import struct

from .magics import GPT_GUID_NAMES, PART_TYPES_MBR
from .readers import read_at

# ═══════════════════════════════════════════════════════════════
# MBR / GPT parsers
# ═══════════════════════════════════════════════════════════════


def parse_mbr(path: Path) -> List[Dict[str, Any]]:
    mbr = read_at(path, 0, 512)
    if mbr[510:512] != b"\x55\xaa" or boot_file_system(mbr):
        return []
    parts = []
    for i in range(4):
        off = 446 + i * 16
        ent = mbr[off:off + 16]
        if len(ent) < 16:
            continue
        status, ptype = ent[0], ent[4]
        lba = struct.unpack_from("<I", ent, 8)[0]
        sectors = struct.unpack_from("<I", ent, 12)[0]
        if ptype == 0 and sectors == 0:
            continue
        parts.append({
            "index": i,
            "bootable": status == 0x80,
            "type_id": f"0x{ptype:02X}",
            "type_name": PART_TYPES_MBR.get(ptype, "Unknown"),
            "start_lba": lba,
            "sectors": sectors,
            "start_offset": lba * 512,
            "size_bytes": sectors * 512,
            "scheme": "MBR",
        })
    return parts

def _guid_str(b: bytes) -> str:
    if len(b) < 16:
        return ""
    d1, d2, d3 = struct.unpack_from("<IHH", b, 0)
    d4 = b[8:10].hex()
    d5 = b[10:16].hex()
    return f"{d1:08X}-{d2:04X}-{d3:04X}-{d4}-{d5}".upper()

def parse_gpt(path: Path) -> List[Dict[str, Any]]:
    hdr = read_at(path, 512, 92)
    if not hdr.startswith(b"EFI PART"):
        return []
    part_lba = struct.unpack_from("<Q", hdr, 72)[0]
    num_parts = struct.unpack_from("<I", hdr, 80)[0]
    part_size = struct.unpack_from("<I", hdr, 84)[0]
    if part_size < 128 or num_parts > 256:
        num_parts = min(num_parts, 128)
        part_size = max(part_size, 128)
    table = read_at(path, part_lba * 512, num_parts * part_size)
    parts = []
    for i in range(num_parts):
        ent = table[i * part_size:(i + 1) * part_size]
        if len(ent) < 128:
            continue
        type_guid = _guid_str(ent[0:16])
        if set(type_guid.replace("-", "")) == {"0"}:
            continue
        first = struct.unpack_from("<Q", ent, 32)[0]
        last = struct.unpack_from("<Q", ent, 40)[0]
        name = ent[56:128].decode("utf-16-le", errors="ignore").rstrip("\x00")
        sectors = last - first + 1
        parts.append({
            "index": i,
            "type_guid": type_guid,
            "type_name": GPT_GUID_NAMES.get(type_guid, "Unknown GPT type"),
            "name": name,
            "start_lba": first,
            "end_lba": last,
            "sectors": sectors,
            "start_offset": first * 512,
            "size_bytes": sectors * 512,
            "scheme": "GPT",
        })
    return parts
