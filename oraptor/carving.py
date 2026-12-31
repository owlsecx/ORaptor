from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List
import hashlib
import mmap

from .extent import find_files
from .magics import CARVE_SIGS
from .readers import read_at

# ═══════════════════════════════════════════════════════════════
# Signature carving
# ═══════════════════════════════════════════════════════════════


def carve_signatures(path: Path, max_scan: int = 64 * 1024 * 1024) -> List[Dict[str, Any]]:
    """Files that start in the first max_scan bytes. The structure of each format
    proves the file and gives its exact end; the image is only mapped read-only."""
    found: List[Dict[str, Any]] = []
    if not path.stat().st_size:
        return found
    with path.open("rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as data:
        for name, magic, kind, ext, largest in CARVE_SIGS:
            for offset, length, whole in find_files(data, magic, kind, largest, max_scan):
                found.append({
                    "type": name, "offset": offset, "offset_hex": hex(offset), "magic": magic.hex(),
                    "length": length, "end": offset + length,
                    "state": "complete" if whole else "cut or damaged", "ext": ext,
                })
    return sorted(found, key=lambda x: x["offset"])

def extract_carved(path: Path, entries: List[Dict[str, Any]],
                   out_dir: Path, limit: int = 50) -> List[str]:
    saved: List[str] = []
    carve_dir = (out_dir / "carved").resolve()
    carve_dir.mkdir(parents=True, exist_ok=True)
    for e in entries[:limit]:
        data = read_at(path, e["offset"], e["length"])
        dest = carve_dir / f"{e['type']}_{e['offset']:012d}{e['ext']}"
        dest.write_bytes(data)
        e["saved_as"] = str(dest)
        e["sha256"] = hashlib.sha256(data).hexdigest()
        saved.append(str(dest))
    return saved
