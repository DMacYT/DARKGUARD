from __future__ import annotations

import ctypes
import subprocess
import sys


def _is_admin() -> bool:
    if sys.platform != "win32":
        return True
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def _restart_as_admin() -> bool:
    """Request elevation through Windows UAC. Returns False if elevation fails/cancels."""
    if sys.platform != "win32" or _is_admin():
        return True
    if getattr(sys, "frozen", False):
        executable = sys.executable
        parameters = subprocess.list2cmdline(sys.argv[1:])
    else:
        executable = sys.executable
        parameters = subprocess.list2cmdline([sys.argv[0], *sys.argv[1:]])
    try:
        result = ctypes.windll.shell32.ShellExecuteW(None, "runas", executable, parameters, None, 1)
        return int(result) > 32
    except Exception:
        return False


if __name__ == "__main__":
    if not _restart_as_admin():
        raise SystemExit("DARKGUARD requires administrator privileges. UAC was cancelled or elevation failed.")
    from darkguard.ui import DarkGuardApp
    app = DarkGuardApp()
    app.protocol("WM_DELETE_WINDOW", app.on_close)
    app.mainloop()
