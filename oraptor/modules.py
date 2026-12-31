from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional

from .carving import carve_signatures, extract_carved
from .colours import C, color, err, nfo, now_str, ok, warn
from .constants import TOOL, VERSION
from .entropy import entropy_map
from .gaps import find_partition_gaps
from .hashing import hash_file, hash_region
from .partitions import parse_gpt, parse_mbr
from .path_safety import safe_out_dir, safe_resolve_file
from .readers import detect_image_type, human_size
from .report_writer import write_report
from .session import LAST_REPORT
from .strings_ioc import extract_strings, ioc_scan_strings
from . import session as sess

# ═══════════════════════════════════════════════════════════════
# Interactive modules
# ═══════════════════════════════════════════════════════════════


def container_note(itype: str) -> None:
    if not itype.startswith(("RAW", "VHD (fixed")):
        warn("This is a container: hashes, carving and offsets refer to the container file, "
             "not to the disk inside it. Convert it to RAW for a full analysis.")

def show_carved(hits: List[Dict[str, Any]], image_size: int, scanned: int) -> None:
    whole = sum(h["state"] == "complete" for h in hits)
    ok(f"{len(hits)} file(s) found, {whole} complete")
    if scanned < image_size:
        warn(f"Only the first {human_size(scanned)} of {human_size(image_size)} were searched")
    for h in hits[:60]:
        print(f"    {h['type']:<7} {h['offset_hex']:<12} {human_size(h['length']):>10}  {h['state']}")
    if len(hits) > 60:
        nfo(f"… and {len(hits) - 60} more, all in the report")

def save_carved(img: Path, hits: List[Dict[str, Any]], limit: int) -> None:
    sess.OUTPUT_DIR = safe_out_dir(str(sess.OUTPUT_DIR))
    saved = extract_carved(img, hits, sess.OUTPUT_DIR, limit=limit)
    ok(f"Extracted {len(saved)} file(s) → {sess.OUTPUT_DIR / 'carved'}")
    if len(hits) > limit:
        warn(f"Limit of {limit} files per run: {len(hits) - limit} not extracted")

def ensure_image() -> Optional[Path]:
    if sess.IMAGE_PATH and sess.IMAGE_PATH.is_file():
        return sess.IMAGE_PATH
    path = input(color("  [»] Path to disk image: ", C.YELLOW)).strip().strip('"')
    if not path:
        err("No path given.")
        return None
    try:
        sess.IMAGE_PATH = safe_resolve_file(path)
        ok(f"Loaded: {sess.IMAGE_PATH}")
        return sess.IMAGE_PATH
    except Exception as e:
        err(str(e))
        return None

def module_identify() -> None:
    img = ensure_image()
    if not img:
        return
    itype, info = detect_image_type(img)
    print()
    nfo(f"Path : {info['path']}")
    nfo(f"Size : {human_size(info['size'])} ({info['size']} bytes)")
    nfo(f"Type : {itype}")
    # sector count estimate
    nfo(f"Sectors (512B): {info['size'] // 512}")
    container_note(itype)
    LAST_REPORT.setdefault("image", info)

def module_partitions() -> None:
    img = ensure_image()
    if not img:
        return
    parts = parse_gpt(img) or parse_mbr(img)
    if not parts:
        warn("No MBR/GPT partitions found (container format or empty).")
        LAST_REPORT["partitions"] = []
        return
    print()
    for p in parts:
        boot = " *" if p.get("bootable") else "  "
        print(color(f"  [{p['index']}]{boot}", C.CYAN) +
              f" {p.get('type_name', '?'):<28} " +
              color(f"LBA {p.get('start_lba', 0):<10}", C.DIM) +
              f" {human_size(p.get('size_bytes', 0))}" +
              (f"  name={p.get('name')}" if p.get("name") else ""))
    gaps = find_partition_gaps(parts, img.stat().st_size)
    if gaps:
        print()
        section = color("  Unallocated / gaps:", C.ORANGE)
        print(section)
        for g in gaps:
            print(f"    {g['label']}: {human_size(g['size'])} @ offset {g['start']}")
    LAST_REPORT["partitions"] = parts
    LAST_REPORT["gaps"] = gaps

def module_hash() -> None:
    img = ensure_image()
    if not img:
        return
    mode = input(color("  [»] Full image hash? [Y/n] (n=first 64MB sample): ", C.YELLOW)).strip().lower()
    if mode in ("", "y", "yes"):
        nfo("Hashing full image (may take a while)…")
        hashes = hash_file(img)
    else:
        nfo("Hashing first 64 MiB sample…")
        hashes = hash_file(img, limit=64 * 1024 * 1024)
        hashes["note"] = "sample=64MiB"
    print()
    for k, v in hashes.items():
        row(k, v)
    LAST_REPORT["hashes"] = hashes

def row(k: str, v: Any) -> None:
    print("  " + color(f"{k:<12}", C.CYAN) + str(v))

def module_carve() -> None:
    img = ensure_image()
    if not img:
        return
    try:
        mb = int(input(color("  [»] Max scan MiB [64]: ", C.YELLOW)).strip() or "64")
    except ValueError:
        mb = 64
    mb = max(1, min(mb, 4096))
    nfo(f"Scanning first {mb} MiB for signatures…")
    hits = carve_signatures(img, max_scan=mb * 1024 * 1024)
    print()
    show_carved(hits, img.stat().st_size, mb * 1024 * 1024)
    if not hits:
        return
    extract = input(color("\n  [»] Extract them? [y/N]: ", C.YELLOW)).strip().lower()
    if extract in ("y", "yes"):
        save_carved(img, hits, 500)
    LAST_REPORT["carved"] = hits

def module_strings() -> None:
    img = ensure_image()
    if not img:
        return
    try:
        off = int(input(color("  [»] Start offset (bytes) [0]: ", C.YELLOW)).strip() or "0")
        length = int(input(color("  [»] Length bytes [4194304]: ", C.YELLOW)).strip() or str(4 * 1024 * 1024))
        min_len = int(input(color("  [»] Min string length [6]: ", C.YELLOW)).strip() or "6")
    except ValueError:
        err("Invalid number.")
        return
    strings = extract_strings(img, offset=max(0, off), length=max(64, length), min_len=max(4, min_len))
    ok(f"{len(strings)} string(s)")
    for s in strings[:40]:
        print(color(f"  @{s['offset']:<12}", C.DIM) + s["string"][:100])
    iocs = ioc_scan_strings(strings)
    if iocs:
        print()
        nfo("IOC hits:")
        for kind, items in iocs.items():
            print(color(f"  [{kind}] ", C.MAGENTA) + f"{len(items)} hit(s)")
            for it in items[:8]:
                print(f"      @{it['offset']}: {it['value']}")
    LAST_REPORT["strings_sample"] = strings[:200]
    LAST_REPORT["iocs"] = {k: v[:50] for k, v in iocs.items()}

def module_entropy() -> None:
    img = ensure_image()
    if not img:
        return
    nfo("Computing block entropy map (64 KiB blocks, up to 512)…")
    emap = entropy_map(img)
    high = [b for b in emap if b["entropy"] > 7.5]
    low = [b for b in emap if b["entropy"] < 2.0]
    ok(f"Blocks analysed: {len(emap)}")
    if len(emap) * 65536 < img.stat().st_size:
        warn(f"Only the first {human_size(len(emap) * 65536)} of {human_size(img.stat().st_size)} were measured")
    nfo(f"High-entropy blocks (>7.5): {len(high)}")
    nfo(f"Low-entropy blocks (<2.0):  {len(low)}")
    for b in high[:15]:
        print(color(f"  @{b['offset']:<12}", C.RED) + f" H={b['entropy']}  {b['hint']}")
    LAST_REPORT["entropy"] = emap

def module_region_hash() -> None:
    img = ensure_image()
    if not img:
        return
    try:
        off = int(input(color("  [»] Offset: ", C.YELLOW)).strip())
        size = int(input(color("  [»] Size bytes: ", C.YELLOW)).strip())
    except ValueError:
        err("Invalid number.")
        return
    if size <= 0 or size > 64 * 1024 * 1024:
        err("Size must be 1 .. 64MiB")
        return
    h = hash_region(img, max(0, off), size)
    for k, v in h.items():
        row(k, v)

def module_full_pipeline() -> None:
    img = ensure_image()
    if not img:
        return
    sess.OUTPUT_DIR = safe_out_dir(str(sess.OUTPUT_DIR))
    itype, info = detect_image_type(img)
    parts = parse_gpt(img) or parse_mbr(img)
    gaps = find_partition_gaps(parts, info["size"])
    container_note(itype)
    nfo("Carving (first 64 MiB)…")
    carved = carve_signatures(img, max_scan=64 * 1024 * 1024)
    show_carved(carved, info["size"], 64 * 1024 * 1024)
    save_carved(img, carved, 500)
    nfo("Hashing the full image…")
    hashes = hash_file(img)
    strings = extract_strings(img, 0, 2 * 1024 * 1024)
    iocs = ioc_scan_strings(strings)
    emap = entropy_map(img, max_blocks=128)
    report = {
        "tool": TOOL,
        "version": VERSION,
        "generated": now_str(),
        "image": {**info, "type": itype},
        "partitions": parts,
        "gaps": gaps,
        "carved": carved,
        "searched_bytes": min(info["size"], 64 * 1024 * 1024),
        "hashes": hashes,
        "iocs": {k: v[:50] for k, v in iocs.items()},
        "entropy_summary": {
            "blocks": len(emap),
            "high": sum(1 for b in emap if b["entropy"] > 7.5),
            "low": sum(1 for b in emap if b["entropy"] < 2.0),
        },
    }
    paths = write_report(report, sess.OUTPUT_DIR)
    LAST_REPORT.clear()
    LAST_REPORT.update(report)
    print()
    for k, v in paths.items():
        ok(f"{k}: {v}")

def module_set_output() -> None:
    path = input(color(f"  [»] Output directory [{sess.OUTPUT_DIR}]: ", C.YELLOW)).strip() or str(sess.OUTPUT_DIR)
    try:
        sess.OUTPUT_DIR = safe_out_dir(path)
        ok(f"Output → {sess.OUTPUT_DIR}")
    except Exception as e:
        err(str(e))

def module_set_image() -> None:
    sess.IMAGE_PATH = None
    ensure_image()
