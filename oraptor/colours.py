from __future__ import annotations

from datetime import datetime
from typing import Any
import os
import sys

# ═══════════════════════════════════════════════════════════════
# Colours & UI helpers
# ═══════════════════════════════════════════════════════════════


def _supports_color() -> bool:
    if os.getenv("NO_COLOR"):
        return False
    return hasattr(sys.stdout, "isatty") and (sys.stdout.isatty() or bool(os.getenv("FORCE_COLOR")))

_C = _supports_color()

class C:
    RED = "\033[91m" if _C else ""; GREEN = "\033[92m" if _C else ""
    YELLOW = "\033[93m" if _C else ""; CYAN = "\033[96m" if _C else ""
    WHITE = "\033[97m" if _C else ""; BOLD = "\033[1m" if _C else ""
    RESET = "\033[0m" if _C else ""; MAGENTA = "\033[95m" if _C else ""
    BLUE = "\033[94m" if _C else ""; DIM = "\033[2m" if _C else ""
    ORANGE = "\033[38;5;208m" if _C else ""

def color(t: Any, c: str) -> str:
    return f"{c}{t}{C.RESET}"

def clear() -> None:
    os.system("cls" if os.name == "nt" else "clear")

def pause() -> None:
    try:
        input(color("\n  [↩] Press Enter…", C.YELLOW))
    except EOFError:
        pass

def now_str() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def ts_compact() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S")

def ok(m: str) -> None: print("  " + color("✔", C.GREEN) + "  " + m)
def err(m: str) -> None: print("  " + color("✘", C.RED) + "  " + color(m, C.RED))
def warn(m: str) -> None: print("  " + color("!", C.ORANGE) + "  " + color(m, C.YELLOW))
def nfo(m: str) -> None: print("  " + color("·", C.CYAN) + "  " + m)
