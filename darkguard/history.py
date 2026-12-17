from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(os.environ.get("LOCALAPPDATA", Path.home() / ".local")) / "DARKGUARD"
LOG = ROOT / "scan-history.jsonl"


def add_event(event: dict) -> None:
    ROOT.mkdir(parents=True, exist_ok=True)
    record = {"timestamp": datetime.now(timezone.utc).isoformat(), **event}
    with LOG.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(record, ensure_ascii=False) + chr(10))


def read_events(limit: int = 200) -> list[dict]:
    if limit <= 0 or not LOG.exists():
        return []
    try:
        lines = LOG.read_text(encoding="utf-8").splitlines()[-limit:]
    except OSError:
        return []
    events = []
    for line in reversed(lines):
        try:
            record = json.loads(line)
            if isinstance(record, dict):
                events.append(record)
        except json.JSONDecodeError:
            continue
    return events
