from __future__ import annotations

from typing import Any, Dict, List

# ═══════════════════════════════════════════════════════════════
# Partition gap finder
# ═══════════════════════════════════════════════════════════════


def find_partition_gaps(parts: List[Dict[str, Any]], image_size: int) -> List[Dict[str, Any]]:
    if not parts:
        return []
    ordered = sorted(parts, key=lambda p: p.get("start_offset", 0))
    gaps = []
    cursor = 512  # after MBR
    # if GPT, skip to after protective
    for p in ordered:
        start = p.get("start_offset", 0)
        if start > cursor:
            gaps.append({
                "start": cursor,
                "end": start,
                "size": start - cursor,
                "label": "unallocated/gap",
            })
        end = start + p.get("size_bytes", 0)
        cursor = max(cursor, end)
    if cursor < image_size:
        gaps.append({
            "start": cursor,
            "end": image_size,
            "size": image_size - cursor,
            "label": "trailing unallocated",
        })
    return gaps
