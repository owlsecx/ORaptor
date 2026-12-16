from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, Optional

# ═══════════════════════════════════════════════════════════════
# Session state
# ═══════════════════════════════════════════════════════════════


OUTPUT_DIR = Path("oraptor_results")
IMAGE_PATH: Optional[Path] = None
LAST_REPORT: Dict[str, Any] = {}
