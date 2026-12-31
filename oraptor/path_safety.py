from __future__ import annotations

from pathlib import Path
import os

# ═══════════════════════════════════════════════════════════════
# Path safety
# ═══════════════════════════════════════════════════════════════


def safe_resolve_file(path: str) -> Path:
    p = Path(path).expanduser().resolve()
    if not p.is_file():
        raise FileNotFoundError(f"Not a file: {p}")
    return p

def safe_out_dir(path: str) -> Path:
    p = Path(path).expanduser().resolve()
    p.mkdir(parents=True, exist_ok=True)
    return p

def safe_join(base: Path, name: str) -> Path:
    clean = Path(name).name
    if not clean or clean in (".", "..") or "/" in name or "\\" in name:
        raise ValueError(f"Unsafe filename: {name!r}")
    out = (base / clean).resolve()
    if not str(out).startswith(str(base.resolve()) + os.sep) and out != base.resolve():
        raise ValueError("Path escape blocked")
    return out
