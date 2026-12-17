from __future__ import annotations

import json
import os
import shutil
import uuid
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(os.environ.get("LOCALAPPDATA", str(Path.home() / ".local"))) / "DARKGUARD" / "Quarantine"
DATA = ROOT / "index.json"


def _load() -> list[dict]:
    try:
        return json.loads(DATA.read_text(encoding="utf-8")) if DATA.exists() else []
    except (OSError, json.JSONDecodeError):
        return []


def _save(items: list[dict]) -> None:
    ROOT.mkdir(parents=True, exist_ok=True)
    temp = DATA.with_suffix(".tmp")
    temp.write_text(json.dumps(items, indent=2), encoding="utf-8")
    temp.replace(DATA)


def list_items() -> list[dict]:
    return _load()


def quarantine_file(source: str | Path) -> dict:
    candidate = Path(source).expanduser()
    if candidate.is_symlink():
        raise ValueError("Symbolic links cannot be quarantined")
    path = candidate.resolve(strict=True)
    if not path.is_file():
        raise ValueError("Only regular files can be quarantined")
    ROOT.mkdir(parents=True, exist_ok=True)
    item_id = uuid.uuid4().hex
    stored = ROOT / f"{item_id}.quarantined"
    original_name = path.name
    shutil.move(str(path), str(stored))
    item = {
        "id": item_id,
        "original_path": str(path),
        "original_name": original_name,
        "stored_path": str(stored),
        "quarantined_at": datetime.now(timezone.utc).isoformat(),
    }
    items = _load()
    items.append(item)
    _save(items)
    return item


def restore_file(item_id: str) -> Path:
    items = _load()
    item = next((entry for entry in items if entry["id"] == item_id), None)
    if not item:
        raise KeyError("Quarantine item not found")
    stored = Path(item["stored_path"])
    original = Path(item["original_path"])
    if not stored.exists():
        raise FileNotFoundError(stored)
    if original.exists():
        raise FileExistsError(f"Restore destination already exists: {original}")
    original.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(stored), str(original))
    _save([entry for entry in items if entry["id"] != item_id])
    return original


def delete_item(item_id: str) -> None:
    items = _load()
    item = next((entry for entry in items if entry["id"] == item_id), None)
    if not item:
        raise KeyError("Quarantine item not found")
    stored = Path(item["stored_path"])
    if stored.exists():
        stored.unlink()
    _save([entry for entry in items if entry["id"] != item_id])
