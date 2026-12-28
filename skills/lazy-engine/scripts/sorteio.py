#!/usr/bin/env python3
"""Lazy Engine: sorteio determinístico (fato + headline + mundo + ponte)."""
from __future__ import annotations

import sys
from pathlib import Path

_SKILL_ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    try:
        from simplicio_video.lazy_engine import main_sorteio_cli
    except ImportError:
        sys.path.insert(0, str(Path(__file__).resolve().parents[5]))
        from simplicio_video.lazy_engine import main_sorteio_cli
    return main_sorteio_cli(_SKILL_ROOT)


if __name__ == "__main__":
    raise SystemExit(main())