from __future__ import annotations

from .colours import C, color
from .constants import VERSION

# ═══════════════════════════════════════════════════════════════
# Banner & forensic warning
# ═══════════════════════════════════════════════════════════════


def banner() -> None:
    print(color(r"""
   ██████╗ ██████╗  █████╗ ██████╗ ████████╗ ██████╗ ██████╗
  ██╔═══██╗██╔══██╗██╔══██╗██╔══██╗╚══██╔══╝██╔═══██╗██╔══██╗
  ██║   ██║██████╔╝███████║██████╔╝   ██║   ██║   ██║██████╔╝
  ██║   ██║██╔══██╗██╔══██║██╔═══╝    ██║   ██║   ██║██╔══██╗
  ╚██████╔╝██║  ██║██║  ██║██║        ██║   ╚██████╔╝██║  ██║
   ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝        ╚═╝    ╚═════╝ ╚═╝  ╚═╝
""", C.RED))
    print(color("  Disk Image Forensics", C.YELLOW, ) + color(f"  {VERSION}", C.ORANGE))
    print(color("  Identify │ Partition │ Carve │ Hash │ Strings │ Report", C.WHITE))
    print(color("  Author : ", C.DIM) + color("khaled.s.haddad", C.CYAN) +
          color("  │  owlsec.org", C.CYAN))
    print()

def forensic_warning() -> None:
    print(color("  ⚠  AUTHORISED FORENSIC USE ONLY — preserve chain of custody.", C.ORANGE))
    print(color("     Analyse images you are authorised to examine.\n", C.DIM))
