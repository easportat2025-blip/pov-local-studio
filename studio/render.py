# -*- coding: utf-8 -*-
"""CLI render POV Story 2.5D local.

Ví dụ:
    python studio/render.py episodes/pod1_tap1.json --preview
    python studio/render.py episodes/pod1_tap1.json
    python studio/render.py episodes/pod1_tap1.json --no-render
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from povlib.render import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
