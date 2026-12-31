from __future__ import annotations

from .interrupt import single_interrupt
import sys

from .colours import C, color, err
from .cli import cli_main


def main() -> None:
    single_interrupt()
    try:
        cli_main()
    except SystemExit:
        raise
    except KeyboardInterrupt:
        print(color("\n  [!] Interrupted — owlsec.org\n", C.YELLOW))
        sys.exit(130)
    except Exception as e:
        err(f"Fatal: {e}")
        sys.exit(1)
