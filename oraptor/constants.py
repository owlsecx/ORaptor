from __future__ import annotations

import sys

# ═══════════════════════════════════════════════════════════════
# Version & Python guard
# ═══════════════════════════════════════════════════════════════


VERSION = "v2.0.0"
TOOL = "ORaptor"

if sys.version_info < (3, 8):
    print("ORaptor requires Python 3.8+", file=sys.stderr)
    sys.exit(1)
