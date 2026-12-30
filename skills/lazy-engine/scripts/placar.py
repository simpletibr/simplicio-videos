#!/usr/bin/env python3
"""Lazy Engine: placar de anúncios testados (base/verdades.csv)."""
from __future__ import annotations

import sys
from pathlib import Path

_SKILL_ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    try:
        from simplicio_video.lazy_engine import main_placar_cli
    except ImportError:
        sys.path.insert(0, str(Path(__file__).resolve().parents[5]))
        from simplicio_video.lazy_engine import main_placar_cli
    argv = sys.argv[1:]
    if not argv or argv[0] not in ("rank", "update", "add"):
        argv = ["rank", *argv]
    return main_placar_cli(_SKILL_ROOT, argv)


if __name__ == "__main__":
    raise SystemExit(main())