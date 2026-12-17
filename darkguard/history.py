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
        stream.write(json.dumps(record, ensure_ascii=False) + "\n")


def read_events(limit: int = 200) -> list[dict]:
    if not LOG.exists():
        return []
    try:
        lines = LOG.read_text(encoding="utf-8").splitlines()[-limit:]
        return [json.loads(line) for line in reversed(lines)]
    except (OSError, json.JSONDecodeError):
        return []
