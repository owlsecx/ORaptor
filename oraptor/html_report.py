from __future__ import annotations

from typing import Any, Dict, List

from .colours import now_str
from .constants import VERSION
from .htmlkit import html_bars, html_chip, html_page, html_search, html_table, html_tiles
from .readers import human_size

# ═══════════════════════════════════════════════════════════════
# HTML report
# ═══════════════════════════════════════════════════════════════


def report_page(report: Dict[str, Any]) -> str:
    """Self-contained page; paths, names and strings of the image are escaped."""
    image, carved = report.get("image", {}), report.get("carved", [])
    whole = sum(c["state"] == "complete" for c in carved)
    size, searched = image.get("size", 0), report.get("searched_bytes", 0)
    body = html_tiles([("Image size", human_size(size), image.get("type", "")),
                       ("Partitions", len(report.get("partitions", [])), "entries"),
                       ("Files found", len(carved), f"{whole} complete"),
                       ("Gaps", len(report.get("gaps", [])), "regions")])
    if report.get("hashes"):
        body += "<h2>Hashes of the image</h2>" + html_table(["Kind", "Value"], [[k.upper(), v] for k, v in report["hashes"].items()])
    if report.get("partitions"):
        body += "<h2>Partitions</h2>" + html_table(
            ["#", "Scheme", "Type", "Name", "Start", "Size"],
            [[(str(p["index"]), "n"), p["scheme"], p["type_name"], p.get("name", ""), (f"{p['start_offset']:,}", "n"),
              (human_size(p["size_bytes"]), "n")] for p in report["partitions"]])
    if report.get("gaps"):
        body += "<h2>Unallocated regions</h2>" + html_table(
            ["Kind", "Start", "Size"], [[g["label"], (f"{g['start']:,}", "n"), (human_size(g["size"]), "n")] for g in report["gaps"]])
    if carved:
        kinds: Dict[str, int] = {}
        for c in carved:
            kinds[c["type"]] = kinds.get(c["type"], 0) + 1
        body += html_bars("Files by type", sorted(kinds.items(), key=lambda x: -x[1]))
        body += "<h2>Files found</h2>" + html_search("Filter by type, hash, name…") + html_table(
            ["Type", "Offset", "Bytes", "State", "SHA-256", "Saved as"],
            [[c["type"], (c["offset_hex"], "n"), (f"{c['length']:,}", "n"),
              (html_chip(c["state"], "ok" if c["state"] == "complete" else "high"), "n"),
              c.get("sha256", ""), c.get("saved_as", "").rsplit("/", 1)[-1]] for c in carved], find=True)
    else:
        body += "<h2>No files found</h2>"
    iocs: List[List[Any]] = [[kind, (f"{i['offset']:,}", "n"), i["value"]] for kind, items in report.get("iocs", {}).items() for i in items]
    if iocs:
        body += "<h2>Indicators in the strings</h2>" + html_table(["Kind", "Offset", "Value"], iocs)
    note = f"only the first {human_size(searched)} of {human_size(size)} were searched for files" if searched < size else ""
    return html_page("ORaptor", VERSION, "khaled.s.haddad · owlsec.org", "disk image report",
                     [("Generated", now_str()), ("Image", str(image.get("path", ""))), ("Type", str(image.get("type", "")))], body, note)
