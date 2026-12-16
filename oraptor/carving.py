from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List
import hashlib
import os

from .magics import CARVE_SIGS
from .path_safety import safe_join
from .readers import read_at

# ═══════════════════════════════════════════════════════════════
# Signature carving
# ═══════════════════════════════════════════════════════════════


def carve_signatures(path: Path, max_scan: int = 64 * 1024 * 1024,
                     chunk: int = 1024 * 1024) -> List[Dict[str, Any]]:
    size = min(path.stat().st_size, max_scan)
    found: List[Dict[str, Any]] = []
    overlap = 64
    buf_prev = b""
    offset = 0
    with path.open("rb") as f:
        while offset < size:
            raw = f.read(min(chunk, size - offset))
            if not raw:
                break
            data = buf_prev + raw
            base = offset - len(buf_prev)
            for name, magic, footer, max_sz in CARVE_SIGS:
                start = 0
                while True:
                    idx = data.find(magic, start)
                    if idx < 0:
                        break
                    abs_off = base + idx
                    entry = {
                        "type": name,
                        "offset": abs_off,
                        "offset_hex": hex(abs_off),
                        "magic": magic.hex(),
                    }
                    if footer:
                        end_rel = data.find(footer, idx + len(magic))
                        if end_rel > 0:
                            end_abs = base + end_rel + len(footer)
                            length = end_abs - abs_off
                            if 0 < length <= max_sz:
                                entry["length"] = length
                                entry["end"] = end_abs
                    found.append(entry)
                    start = idx + 1
            buf_prev = data[-overlap:]
            offset += len(raw)
    # de-dupe by (type, offset)
    uniq = {}
    for e in found:
        uniq[(e["type"], e["offset"])] = e
    return sorted(uniq.values(), key=lambda x: x["offset"])

def extract_carved(path: Path, entries: List[Dict[str, Any]],
                   out_dir: Path, limit: int = 50) -> List[str]:
    saved = []
    carve_dir = safe_join(out_dir, "carved") if False else (out_dir / "carved")
    carve_dir.mkdir(parents=True, exist_ok=True)
    # ensure carve_dir under out_dir
    carve_dir = carve_dir.resolve()
    if not str(carve_dir).startswith(str(out_dir.resolve()) + os.sep):
        raise ValueError("carve path escape")
    count = 0
    for e in entries:
        if "length" not in e:
            continue
        if count >= limit:
            break
        data = read_at(path, e["offset"], e["length"])
        fname = f"{e['type']}_{e['offset']:012d}.bin"
        dest = carve_dir / fname
        dest.write_bytes(data)
        e["saved_as"] = str(dest)
        e["sha256"] = hashlib.sha256(data).hexdigest()
        saved.append(str(dest))
        count += 1
    return saved
