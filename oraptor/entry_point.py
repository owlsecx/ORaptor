from __future__ import annotations

import signal
import sys

from .colours import C, color, err
from .cli import main as _main


def main():
    signal.signal(signal.SIGINT, lambda s, f: (print(color("\n  [!] Interrupted — owlsec.org\n", C.YELLOW)), sys.exit(0)))
    try:
        _main()
    except SystemExit:
        raise
    except Exception as e:
        err(f"Fatal: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
