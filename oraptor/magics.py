from __future__ import annotations

# ═══════════════════════════════════════════════════════════════
# Image magic / partition / carve tables
# ═══════════════════════════════════════════════════════════════


MAGICS = [
    (b"EVF\x09\x0d\x0a\xff\x00", "EWF/E01"),
    (b"KDMV", "VMDK"),
    (b"<<< Oracle VM VirtualBox Disk Image >>>", "VDI"),
    (b"QFI\xfb", "QCOW2"),
    (b"conectix", "VHD"),
    (b"vhdxfile", "VHDX"),
]

PART_TYPES_MBR = {
    0x00: "Empty", 0x01: "FAT12", 0x04: "FAT16", 0x05: "Extended",
    0x06: "FAT16B", 0x07: "NTFS/exFAT", 0x0B: "FAT32", 0x0C: "FAT32 LBA",
    0x0E: "FAT16 LBA", 0x0F: "Extended LBA", 0x11: "Hidden FAT12",
    0x27: "Windows RE", 0x82: "Linux swap", 0x83: "Linux",
    0x85: "Linux extended", 0x8E: "Linux LVM", 0xA5: "FreeBSD",
    0xA6: "OpenBSD", 0xA9: "NetBSD", 0xAF: "HFS/HFS+",
    0xEE: "GPT protective", 0xEF: "EFI system", 0xFD: "Linux RAID",
}

GPT_GUID_NAMES = {
    "C12A7328-F81F-11D2-BA4B-00A0C93EC93B": "EFI System",
    "EBD0A0A2-B9E5-4433-87C0-68B6B72699C7": "Microsoft basic data",
    "E3C9E316-0B5C-4DB8-817D-F92DF00215AE": "Microsoft reserved",
    "DE94BBA4-06D1-4D40-A16A-BFD50179D6AC": "Windows RE",
    "0FC63DAF-8483-4772-8E79-3D69D8477DE4": "Linux filesystem",
    "0657FD6D-A4AB-43C4-84E5-0933C84B4F4F": "Linux swap",
    "E6D6D379-F507-44C2-A23C-238F2A3DF928": "Linux LVM",
    "48465300-0000-11AA-AA11-00306543ECAC": "Apple HFS+",
    "7C3457EF-0000-11AA-AA11-00306543ECAC": "Apple APFS",
}

# Signature carving table: (name, first bytes, format to follow, extension, max_size)
CARVE_SIGS = [
    ("JPEG", b"\xff\xd8\xff", "jpeg", ".jpg", 25 * 1024 * 1024),
    ("PNG",  b"\x89PNG\r\n\x1a\n", "png", ".png", 50 * 1024 * 1024),
    ("GIF",  b"GIF8", "gif", ".gif", 20 * 1024 * 1024),
    ("PDF",  b"%PDF-", "pdf", ".pdf", 80 * 1024 * 1024),
    ("ZIP",  b"PK\x03\x04", "zip", ".zip", 100 * 1024 * 1024),
    ("GZIP", b"\x1f\x8b\x08", "gzip", ".gz", 50 * 1024 * 1024),
    ("7Z",   b"7z\xbc\xaf\x27\x1c", "7z", ".7z", 100 * 1024 * 1024),
    ("RAR",  b"Rar!\x1a\x07", "rar", ".rar", 100 * 1024 * 1024),
    ("ELF",  b"\x7fELF", "elf", ".elf", 40 * 1024 * 1024),
    ("PE",   b"MZ", "pe", ".exe", 40 * 1024 * 1024),
    ("SQLite", b"SQLite format 3\x00", "sqlite", ".sqlite", 50 * 1024 * 1024),
    ("OLE",  b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1", "ole", ".ole", 40 * 1024 * 1024),
]
