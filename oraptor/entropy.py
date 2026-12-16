from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List
import math

# ═══════════════════════════════════════════════════════════════
# Entropy map
# ═══════════════════════════════════════════════════════════════


def block_entropy(data: bytes) -> float:
    if not data:
        return 0.0
    freq = [0] * 256
    for b in data:
        freq[b] += 1
    import math
    ent = 0.0
    n = len(data)
    for c in freq:
        if c:
            p = c / n
            ent -= p * math.log2(p)
    return ent

def entropy_map(path: Path, block: int = 65536, max_blocks: int = 512) -> List[Dict[str, Any]]:
    size = path.stat().st_size
    results = []
    with path.open("rb") as f:
        for i in range(max_blocks):
            off = i * block
            if off >= size:
                break
            chunk = f.read(block)
            if not chunk:
                break
            e = block_entropy(chunk)
            results.append({
                "offset": off,
                "entropy": round(e, 3),
                "hint": "high/encrypted-or-compressed" if e > 7.5 else (
                    "medium" if e > 5.0 else "low/structured"),
            })
    return results
