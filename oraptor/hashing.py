from __future__ import annotations

from pathlib import Path
from typing import Dict, Optional, Tuple
import hashlib

from .readers import read_at

# ═══════════════════════════════════════════════════════════════
# Hashing (chunked, path-safe)
# ═══════════════════════════════════════════════════════════════


def hash_file(path: Path, algos: Tuple[str, ...] = ("md5", "sha1", "sha256"),
              limit: Optional[int] = None) -> Dict[str, str]:
    hs = {a: hashlib.new(a) for a in algos}
    done = 0
    with path.open("rb") as f:
        while True:
            chunk = f.read(1024 * 1024)
            if not chunk:
                break
            if limit is not None and done + len(chunk) > limit:
                chunk = chunk[: max(0, limit - done)]
            for h in hs.values():
                h.update(chunk)
            done += len(chunk)
            if limit is not None and done >= limit:
                break
    return {a: h.hexdigest() for a, h in hs.items()}

def hash_region(path: Path, offset: int, size: int) -> Dict[str, str]:
    data = read_at(path, offset, size)
    return {
        "md5": hashlib.md5(data).hexdigest(),
        "sha256": hashlib.sha256(data).hexdigest(),
        "size": str(len(data)),
        "offset": hex(offset),
    }
