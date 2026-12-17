from __future__ import annotations

import json
import os
from collections import deque
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(os.environ.get("LOCALAPPDATA", Path.home() / ".local")) / "DARKGUARD"
LOG = ROOT / "scan-history.jsonl"


def add_event(event: dict) -> None:
    ROOT.mkdir(parents=True, exist_ok=True)
    record = {"timestamp": datetime.now(timezone.utc).isoformat(), **event}
    with LOG.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(record, ensure_ascii=False) + chr(10))


def read_events(limit: int = 200, max_bytes: int = 2_000_000) -> list[dict]:
    """Read only a bounded tail of the journal; newest records first."""
    if limit <= 0 or max_bytes <= 0 or not LOG.exists():
        return []
    try:
        with LOG.open("rb") as stream:
            stream.seek(0, os.SEEK_END)
            size = stream.tell()
            stream.seek(max(0, size - max_bytes))
            data = stream.read(max_bytes)
        lines = data.decode("utf-8", errors="replace").splitlines()
    except OSError:
        return []
    parsed = deque(maxlen=limit)
    for line in lines:
        try:
            record = json.loads(line)
            if isinstance(record, dict):
                parsed.append(record)
        except json.JSONDecodeError:
            continue
    return list(reversed(parsed))
