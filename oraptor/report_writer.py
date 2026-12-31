from __future__ import annotations

from pathlib import Path
from typing import Any, Dict
import csv
import json

from .colours import now_str, ts_compact
from .constants import VERSION
from .html_report import report_page
from .path_safety import safe_join, safe_out_dir
from .readers import human_size

# ═══════════════════════════════════════════════════════════════
# Report writers (JSON/TXT/CSV/HTML)
# ═══════════════════════════════════════════════════════════════


def write_report(report: Dict[str, Any], out_dir: Path) -> Dict[str, str]:
    out_dir = safe_out_dir(str(out_dir))
    stamp = ts_compact()
    paths = {}
    jpath = safe_join(out_dir, f"oraptor_report_{stamp}.json")
    jpath.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    paths["json"] = str(jpath)

    tpath = safe_join(out_dir, f"oraptor_report_{stamp}.txt")
    lines = [
        f"ORaptor {VERSION} Report — {now_str()}",
        f"Image: {report.get('image', {}).get('path')}",
        f"Type : {report.get('image', {}).get('type')}",
        f"Size : {human_size(report.get('image', {}).get('size', 0))}",
        "",
        f"Partitions: {len(report.get('partitions', []))}",
    ]
    for p in report.get("partitions", []):
        lines.append(
            f"  [{p.get('index')}] {p.get('type_name')} "
            f"off={p.get('start_offset')} size={human_size(p.get('size_bytes', 0))}"
        )
    lines.append(f"\nFiles found: {len(report.get('carved', []))}")
    for c in report.get("carved", []):
        lines.append(f"  {c.get('type')} @ {c.get('offset_hex')} len={c.get('length', '?')} {c.get('state', '')}")
    lines.append(f"\nGaps: {len(report.get('gaps', []))}")
    for g in report.get("gaps", []):
        lines.append(f"  {g.get('label')} {human_size(g.get('size', 0))} @ {g.get('start')}")
    if report.get("hashes"):
        lines.append("\nHashes:")
        for k, v in report["hashes"].items():
            lines.append(f"  {k}: {v}")
    tpath.write_text("\n".join(lines) + "\n", encoding="utf-8")
    paths["txt"] = str(tpath)

    # CSV of carved
    if report.get("carved"):
        cpath = safe_join(out_dir, f"oraptor_carved_{stamp}.csv")
        with cpath.open("w", newline="", encoding="utf-8") as cf:
            w = csv.DictWriter(cf, fieldnames=["type", "offset", "offset_hex", "length", "state", "sha256", "saved_as"])
            w.writeheader()
            for row in report["carved"]:
                w.writerow({k: row.get(k, "") for k in w.fieldnames})
        paths["csv"] = str(cpath)

    # HTML
    hpath = safe_join(out_dir, f"oraptor_report_{stamp}.html")
    hpath.write_text(report_page(report), encoding="utf-8")
    paths["html"] = str(hpath)
    return paths
