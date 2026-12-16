from __future__ import annotations

from pathlib import Path
from typing import Any, Dict
import csv
import json

from .colours import now_str, ts_compact
from .constants import VERSION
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
    lines.append(f"\nCarved hits: {len(report.get('carved', []))}")
    for c in report.get("carved", [])[:40]:
        lines.append(f"  {c.get('type')} @ {c.get('offset_hex')} len={c.get('length', '?')}")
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
            w = csv.DictWriter(cf, fieldnames=["type", "offset", "offset_hex", "length", "sha256", "saved_as"])
            w.writeheader()
            for row in report["carved"]:
                w.writerow({k: row.get(k, "") for k in w.fieldnames})
        paths["csv"] = str(cpath)

    # HTML
    hpath = safe_join(out_dir, f"oraptor_report_{stamp}.html")
    rows = "".join(
        f"<tr><td>{c.get('type')}</td><td>{c.get('offset_hex')}</td>"
        f"<td>{c.get('length', '')}</td><td>{c.get('sha256', '')[:16]}…</td></tr>"
        for c in report.get("carved", [])[:200]
    )
    html = f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<title>ORaptor Report</title>
<style>
body{{background:#0d1117;color:#e6edf3;font-family:Consolas,monospace;padding:24px}}
h1{{color:#39c5cf}} table{{border-collapse:collapse;width:100%}}
td,th{{border:1px solid #30363d;padding:6px 10px}} th{{color:#58a6ff}}
.dim{{color:#8b949e}}
</style></head><body>
<h1>ORaptor {VERSION}</h1>
<p class="dim">{now_str()} — owlsec.org</p>
<p><b>Image:</b> {report.get('image', {}).get('path')}<br>
<b>Type:</b> {report.get('image', {}).get('type')}<br>
<b>Size:</b> {human_size(report.get('image', {}).get('size', 0))}</p>
<h2>Carved signatures</h2>
<table><tr><th>Type</th><th>Offset</th><th>Length</th><th>SHA256</th></tr>
{rows or '<tr><td colspan=4>none</td></tr>'}
</table>
</body></html>"""
    hpath.write_text(html, encoding="utf-8")
    paths["html"] = str(hpath)
    return paths
