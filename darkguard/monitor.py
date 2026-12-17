from __future__ import annotations

import os
import time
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
        self._last_seen = {}\n        self._changes = deque()\n        self._last_burst_alert = 0.0

    def _queue(self, raw_path):
        path = str(raw_path)
        now = time.monotonic()
        with self._lock:
            if now - self._last_seen.get(path, 0) < 1.5:
                return
            self._last_seen[path] = now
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
            # Wait briefly for common copy/write operations to settle.
            first = path.stat()
            time.sleep(0.8)
            second = path.stat()
            if first.st_size != second.st_size or first.st_mtime_ns != second.st_mtime_ns:
                return
            result = inspect_file(path)
            if path.suffix.lower() in EXECUTABLE_SUFFIXES:
                result["defender"] = scan_with_defender(path, timeout=120)
            if result["status"] in {"threat", "suspicious", "error"} or result.get("defender", {}).get("status") in {"review", "error"}:
                self.callback(result)
        except (OSError, PermissionError):
            pass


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
                return
            path = Path(folder).expanduser().resolve()
            if not path.is_dir():
                raise ValueError("Select an existing folder")
            self.observer = Observer()
            self.observer.schedule(_Handler(self.callback), str(path), recursive=True)
            self.observer.start()

    def stop(self):
        with self._lock:
            if self.observer:
                self.observer.stop()
                self.observer.join(timeout=3)
                self.observer = None
