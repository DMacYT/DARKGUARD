from __future__ import annotations

import time
from collections import deque
from pathlib import Path
from threading import Lock, Thread

try:
    from watchdog.events import FileSystemEventHandler
    from watchdog.observers import Observer
except ImportError:
    FileSystemEventHandler = object
    Observer = None

from .engine import EXECUTABLE_SUFFIXES, inspect_file
from .defender import scan_with_defender


class _Handler(FileSystemEventHandler):
    def __init__(self, callback):
        self.callback = callback
        self._lock = Lock()
        self._last_seen = {}
        self._changes = deque()
        self._last_burst_alert = float("-inf")

    def _queue(self, raw_path):
        path = str(raw_path)
        now = time.monotonic()
        with self._lock:
            if now - self._last_seen.get(path, 0) < 1.5:
                return
            self._last_seen[path] = now
            self._changes.append(now)
            while self._changes and now - self._changes[0] > 10:
                self._changes.popleft()
            burst = len(self._changes)
            alert_burst = burst >= 25 and now - self._last_burst_alert >= 30
            if alert_burst:
                self._last_burst_alert = now

        if alert_burst:
            self.callback({
                "path": path,
                "status": "ransomware_alert",
                "reason": (
                    f"High file-change burst: {burst} distinct changes in 10 seconds. "
                    "Review the responsible application. Legitimate bulk operations can trigger this heuristic."
                ),
            })
        Thread(target=self._check, args=(Path(path),), daemon=True).start()

    def on_created(self, event):
        if not event.is_directory:
            self._queue(event.src_path)

    def on_modified(self, event):
        if not event.is_directory:
            self._queue(event.src_path)

    def on_moved(self, event):
        if not event.is_directory:
            self._queue(event.dest_path)

    def _check(self, path: Path):
        try:
            if not path.is_file() or path.is_symlink():
                return
            first = path.stat()
            time.sleep(0.8)
            second = path.stat()
            if first.st_size != second.st_size or first.st_mtime_ns != second.st_mtime_ns:
                return
            result = inspect_file(path)
            if path.suffix.lower() in EXECUTABLE_SUFFIXES:
                result["defender"] = scan_with_defender(path, timeout=120)
            if (
                result.get("status") in {"threat", "suspicious", "error"}
                or result.get("defender", {}).get("status") in {"review", "error"}
            ):
                self.callback(result)
        except (OSError, PermissionError):
            pass

    def reset(self):
        with self._lock:
            self._last_seen.clear()
            self._changes.clear()
            self._last_burst_alert = float("-inf")


class FileMonitor:
    """Best-effort folder event watcher, not a kernel on-access filesystem filter."""

    def __init__(self, callback):
        self.callback = callback
        self.observer = None
        self._lock = Lock()

    @property
    def available(self):
        return Observer is not None

    @property
    def running(self):
        return bool(self.observer and self.observer.is_alive())

    def start(self, folder: str | Path):
        if not self.available:
            raise RuntimeError("watchdog is not installed")
        with self._lock:
            if self.observer and self.observer.is_alive():
                raise RuntimeError("Stop the current watcher before starting another folder")
            path = Path(folder).expanduser().resolve()
            if not path.is_dir():
                raise ValueError("Select an existing folder")
            observer = Observer()
            observer.schedule(_Handler(self.callback), str(path), recursive=True)
            observer.start()
            self.observer = observer

    def stop(self):
        with self._lock:
            observer = self.observer
            self.observer = None
        if observer:
            observer.stop()
            observer.join(timeout=5)
