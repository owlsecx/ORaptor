from __future__ import annotations

from .banner import banner, forensic_warning
from .colours import C, clear, color, err, now_str, pause, warn
from .help_text import show_help
from .modules import module_carve, module_entropy, module_full_pipeline, module_hash, module_identify, module_partitions, module_region_hash, module_set_image, module_set_output, module_strings
from . import session as sess

# ═══════════════════════════════════════════════════════════════
# Main menu
# ═══════════════════════════════════════════════════════════════


MENU = [
    ("1", "Set / Load Image", "Choose disk image path", module_set_image),
    ("2", "Identify", "Type, size, sector count", module_identify),
    ("3", "Partitions", "MBR/GPT + unallocated gaps", module_partitions),
    ("4", "Hash Image", "MD5/SHA1/SHA256", module_hash),
    ("5", "Carve Signatures", "Recover files by magic", module_carve),
    ("6", "Strings + IOC", "Extract strings & indicators", module_strings),
    ("7", "Entropy Map", "Find encrypted/compressed zones", module_entropy),
    ("8", "Region Hash", "Hash offset+length window", module_region_hash),
    ("9", "Full Pipeline", "All-in-one report export", module_full_pipeline),
    ("O", "Output Dir", "Set report/carve directory", module_set_output),
]

def main_menu() -> None:
    forensic_warning()
    while True:
        clear()
        banner()
        print(color(f"  {now_str()}", C.DIM))
        if sess.IMAGE_PATH:
            print(color(f"  Image: {sess.IMAGE_PATH}", C.GREEN))
        print(color(f"  Out  : {sess.OUTPUT_DIR}", C.DIM))
        print()
        for key, name, desc, _ in MENU:
            print("  " + color(f"[{key}]", C.CYAN) + f"  {color(name, C.WHITE):<22} " +
                  color("─ " + desc, C.DIM))
        print()
        print("  " + color("[H]", C.YELLOW) + "  Help")
        print("  " + color("[0]", C.RED) + "  Exit")
        print(color("  " + "─" * 64, C.CYAN))
        try:
            choice = input(color("\n  [»] Select: ", C.YELLOW)).strip().upper()
        except (EOFError, KeyboardInterrupt):
            print(color("\n  [✔] Goodbye — owlsec.org  🦉\n", C.GREEN))
            return
        if choice in ("0", "Q", "X"):
            print(color("\n  [✔] Goodbye — owlsec.org  🦉\n", C.GREEN))
            return
        if choice == "H":
            show_help()
            pause()
            continue
        fn = None
        for key, _, _, func in MENU:
            if key == choice:
                fn = func
                break
        if not fn:
            err("Invalid option.")
            pause()
            continue
        try:
            fn()
        except KeyboardInterrupt:
            warn("Interrupted.")
        except Exception as e:
            err(str(e))
        pause()
