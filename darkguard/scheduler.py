from __future__ import annotations

import json
import os
import threading
import time
from pathlib import Path
from typing import Callable

ROOT = Path(os.environ.get("LOCALAPPDATA", Path.home() / ".local")) / "DARKGUARD"
CONFIG = ROOT / "schedule.json"


def load_schedule():
    try:
        data = json.loads(CONFIG.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {"enabled": False, "interval_hours": 24, "folder": str(Path.home())}
    except (OSError, ValueError):
        return {"enabled": False, "interval_hours": 24, "folder": str(Path.home())}


def save_schedule(enabled: bool, interval_hours: int, folder: str):
    if interval_hours not in {6, 12, 24, 48, 168}:
        raise ValueError("Unsupported scan interval")
    path = Path(folder).expanduser()
    if not path.is_dir():
        raise ValueError("Choose an existing scan folder")
    ROOT.mkdir(parents=True, exist_ok=True)
    data = {"enabled": bool(enabled), "interval_hours": interval_hours, "folder": str(path.resolve())}
    temporary = CONFIG.with_suffix(".tmp")
    temporary.write_text(json.dumps(data, indent=2), encoding="utf-8")
    temporary.replace(CONFIG)
    return data


class ScanScheduler:
    """In-app scheduler; scans only while DARKGUARD remains open."""
    def __init__(self, callback: Callable[[str], None]):
        self.callback = callback
        self.stop_event = threading.Event()
        self.thread = None

    def start(self):
        if self.thread and self.thread.is_alive():
            return
        self.stop_event.clear()
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def stop(self):
        self.stop_event.set()

    def _run(self):
        signature = None
        next_run = None
        while not self.stop_event.is_set():
            schedule = load_schedule()
            current = (bool(schedule.get("enabled")), int(schedule.get("interval_hours", 24)), str(schedule.get("folder", "")))
            if current != signature:
                signature = current
                next_run = time.monotonic() + current[1] * 3600 if current[0] else None
            if next_run is not None and time.monotonic() >= next_run:
                folder = Path(current[2])
                if folder.is_dir():
                    try:
                        self.callback(str(folder))
                    except Exception:
                        pass
                next_run = time.monotonic() + current[1] * 3600
            self.stop_event.wait(2)
