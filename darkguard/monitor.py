from __future__ import annotations

from pathlib import Path
from threading import Lock

try:
    from watchdog.events import FileSystemEventHandler
    from watchdog.observers import Observer
except ImportError:  # Optional dependency
    FileSystemEventHandler = object
    Observer = None

from .engine import inspect_file


class _Handler(FileSystemEventHandler):
    def __init__(self, callback):
        self.callback = callback
    def on_created(self, event):
        if not event.is_directory:
            self._check(event.src_path)
    def on_modified(self, event):
        if not event.is_directory:
            self._check(event.src_path)
    def on_moved(self, event):
        if not event.is_directory:
            self._check(event.dest_path)
    def _check(self, raw_path):
        try:
            result = inspect_file(Path(raw_path))
            if result["status"] in {"threat", "suspicious", "error"}:
                self.callback(result)
        except OSError:
            pass


class FileMonitor:
    """Experimental notification watcher; not an on-access filesystem filter."""
    def __init__(self, callback):
        self.callback = callback
        self.observer = None
        self._lock = Lock()
    @property
    def available(self):
        return Observer is not None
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
                self.observer.stop(); self.observer.join(timeout=3); self.observer = None
