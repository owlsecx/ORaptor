from __future__ import annotations

from .colours import C, color

# ═══════════════════════════════════════════════════════════════
# Help
# ═══════════════════════════════════════════════════════════════


def show_help() -> None:
    print(color("\n  ORaptor — Disk Image Forensics Help\n", C.CYAN, ))
    help_lines = [
        "Identify image type (RAW/E01/VMDK/VDI/QCOW2/VHD/VHDX)",
        "Parse MBR & GPT partition tables + unallocated gaps",
        "Signature carve: JPEG PNG GIF PDF ZIP GZIP 7Z RAR ELF PE SQLite OLE",
        "Chunked MD5/SHA1/SHA256 hashing (full or sampled)",
        "Region hashing for offset/length windows",
        "ASCII strings + IOC extraction (URL/IP/email/paths)",
        "Block entropy map (crypto/compressed region hints)",
        "Full pipeline → JSON/TXT/CSV/HTML reports",
        "",
        "CLI:",
        "  ORaptor --help",
        "  ORaptor --image /path/disk.img --identify",
        "  ORaptor --image /path/disk.img --full --output /tmp/out",
        "  ORaptor --image /path/disk.img --carve --scan-mb 128",
    ]
    for ln in help_lines:
        print("  " + color("·", C.DIM) + " " + ln)
    print()
