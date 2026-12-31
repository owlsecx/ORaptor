from __future__ import annotations

from pathlib import Path
import argparse
import sys

from .banner import banner, forensic_warning
from .carving import carve_signatures
from .colours import err, now_str, ok, warn
from .constants import TOOL, VERSION
from .entropy import entropy_map
from .gaps import find_partition_gaps
from .hashing import hash_file
from .menu import main_menu
from .modules import module_identify, module_partitions, row, save_carved, show_carved
from .partitions import parse_gpt, parse_mbr
from .path_safety import safe_out_dir, safe_resolve_file
from .readers import detect_image_type
from .report_writer import write_report
from .session import LAST_REPORT
from .strings_ioc import extract_strings, ioc_scan_strings
from . import session as sess

# ═══════════════════════════════════════════════════════════════
# Command-line interface
# ═══════════════════════════════════════════════════════════════


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="ORaptor", description=f"ORaptor {VERSION} — Disk Image Forensics")
    p.add_argument("--image", "-i", metavar="PATH", help="Disk image path")
    p.add_argument("--output", "-o", default="oraptor_results", help="Output directory")
    p.add_argument("--identify", action="store_true")
    p.add_argument("--partitions", action="store_true")
    p.add_argument("--hash", action="store_true")
    p.add_argument("--carve", action="store_true")
    p.add_argument("--scan-mb", type=int, default=64, help="Carve scan size in MiB")
    p.add_argument("--strings", action="store_true")
    p.add_argument("--entropy", action="store_true")
    p.add_argument("--full", action="store_true", help="Full pipeline + report")
    p.add_argument("--no-warn", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {VERSION}")
    return p

def run_cli(args: argparse.Namespace) -> None:
    sess.OUTPUT_DIR = safe_out_dir(args.output)
    if not args.image:
        err("--image required in CLI mode")
        sys.exit(1)
    sess.IMAGE_PATH = safe_resolve_file(args.image)
    if not args.no_warn:
        forensic_warning()
    banner()
    if args.identify or args.full:
        module_identify()
    if args.partitions or args.full:
        module_partitions()
    if args.hash:
        hashes = hash_file(sess.IMAGE_PATH)
        for k, v in hashes.items():
            row(k, v)
        LAST_REPORT["hashes"] = hashes
    if args.carve or args.full:
        searched = max(1, args.scan_mb) * 1024 * 1024
        hits = carve_signatures(sess.IMAGE_PATH, max_scan=searched)
        show_carved(hits, sess.IMAGE_PATH.stat().st_size, searched)
        save_carved(sess.IMAGE_PATH, hits, 500)
        LAST_REPORT["carved"] = hits
    if args.strings:
        strings = extract_strings(sess.IMAGE_PATH)
        iocs = ioc_scan_strings(strings)
        ok(f"{len(strings)} strings, IOC kinds={list(iocs)}")
        if sess.IMAGE_PATH.stat().st_size > 4 * 1024 * 1024:
            warn("Strings come from the first 4 MiB; the menu can read any region")
        LAST_REPORT["iocs"] = iocs
    if args.entropy or args.full:
        emap = entropy_map(sess.IMAGE_PATH)
        ok(f"entropy blocks={len(emap)} high={sum(1 for b in emap if b['entropy']>7.5)}")
        LAST_REPORT["entropy"] = emap
    if args.full:
        itype, info = detect_image_type(sess.IMAGE_PATH)
        parts = LAST_REPORT.get("partitions") or (parse_gpt(sess.IMAGE_PATH) or parse_mbr(sess.IMAGE_PATH))
        report = {
            "tool": TOOL, "version": VERSION, "generated": now_str(),
            "image": {**info, "type": itype},
            "partitions": parts,
            "gaps": find_partition_gaps(parts, info["size"]),
            "carved": LAST_REPORT.get("carved", []),
            "searched_bytes": min(info["size"], max(1, args.scan_mb) * 1024 * 1024),
            "hashes": LAST_REPORT.get("hashes") or hash_file(sess.IMAGE_PATH),
            "iocs": LAST_REPORT.get("iocs", {}),
        }
        paths = write_report(report, sess.OUTPUT_DIR)
        for k, v in paths.items():
            ok(f"{k}: {v}")

def cli_main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    cli = any([args.image and (args.identify or args.partitions or args.hash or
                               args.carve or args.strings or args.entropy or args.full)])
    if cli:
        run_cli(args)
    else:
        if args.image:
            sess.IMAGE_PATH = safe_resolve_file(args.image)
        if args.output:
            sess.OUTPUT_DIR = Path(args.output)
        main_menu()
