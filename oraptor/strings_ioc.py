from __future__ import annotations

from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List
import re

from .readers import read_at

# ═══════════════════════════════════════════════════════════════
# Strings & IOC extraction
# ═══════════════════════════════════════════════════════════════


def extract_strings(path: Path, offset: int = 0, length: int = 4 * 1024 * 1024,
                    min_len: int = 6) -> List[Dict[str, Any]]:
    data = read_at(path, offset, length)
    pat = re.compile(rb"[\x20-\x7e]{" + str(min_len).encode() + rb",}")
    out = []
    for m in pat.finditer(data):
        s = m.group().decode("ascii", errors="ignore")
        out.append({"offset": offset + m.start(), "string": s[:500]})
        if len(out) >= 5000:
            break
    return out

IOC_PATTERNS = [
    ("url", re.compile(r"https?://[^\s\"'<>]{6,200}", re.I)),
    ("ipv4", re.compile(r"\b(?:(?:25[0-5]|2[0-4]\d|[01]?\d\d?)\.){3}(?:25[0-5]|2[0-4]\d|[01]?\d\d?)\b")),
    ("email", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")),
    ("path_unix", re.compile(r"/(?:bin|etc|home|tmp|usr|var|opt|root)/[\w./-]{3,120}")),
    ("path_win", re.compile(r"[A-Za-z]:\\(?:Users|Windows|Program Files)[\w\\ .-]{0,120}", re.I)),
]

def ioc_scan_strings(strings: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
    hits: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for item in strings:
        s = item["string"]
        for name, rx in IOC_PATTERNS:
            for m in rx.finditer(s):
                hits[name].append({"offset": item["offset"], "value": m.group()[:200]})
                if len(hits[name]) >= 200:
                    break
    return dict(hits)
