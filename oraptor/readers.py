from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, Tuple

from .magics import MAGICS

# ═══════════════════════════════════════════════════════════════
# Core readers & image-type detection
# ═══════════════════════════════════════════════════════════════


def read_at(path: Path, offset: int, size: int) -> bytes:
    with path.open("rb") as f:
        f.seek(offset)
        return f.read(size)

def boot_file_system(sector: bytes) -> str:
    """Name of the file system when the first sector is a boot sector, not a partition table."""
    if sector[510:512] != b"\x55\xaa":
        return ""
    if sector[3:7] == b"NTFS" or sector[3:8] == b"EXFAT":
        return sector[3:8].decode("ascii", "replace").strip()
    return "FAT" if b"FAT" in (sector[54:57], sector[82:85]) else ""

def detect_image_type(path: Path) -> Tuple[str, Dict[str, Any]]:
    head = read_at(path, 0, 512)
    info: Dict[str, Any] = {"size": path.stat().st_size, "path": str(path)}
    for magic, name in MAGICS:
        if head.startswith(magic) or magic in head[:64]:
            info["type"] = name
            return name, info
    if info["size"] >= 512 and read_at(path, info["size"] - 512, 8) == b"conectix":
        info["type"] = "VHD (fixed size)"           # its header stands at the end of the file
        return info["type"], info
    if boot_file_system(head):
        info["type"] = f"RAW ({boot_file_system(head)} volume, no partition table)"
        return info["type"], info
    # MBR signature?
    if len(head) >= 512 and head[510:512] == b"\x55\xaa":
        info["type"] = "RAW (MBR signature present)"
        return info["type"], info
    # GPT at LBA1
    lba1 = read_at(path, 512, 8)
    if lba1.startswith(b"EFI PART"):
        info["type"] = "RAW (GPT)"
        return info["type"], info
    info["type"] = "RAW / unknown"
    return info["type"], info

def human_size(n: int) -> str:
    for u in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024:
            return f"{n:.1f} {u}" if u != "B" else f"{n} B"
        n /= 1024  # type: ignore
    return f"{n:.1f} PB"
