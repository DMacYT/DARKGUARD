from __future__ import annotations

import sys
from pathlib import Path


def resource_path(relative: str) -> Path:
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
    return base / relative


def apply_window_icon(window) -> None:
    icon = resource_path("assets/darkguard.ico")
    if icon.exists():
        try:
            window.iconbitmap(str(icon))
        except Exception:
            pass
