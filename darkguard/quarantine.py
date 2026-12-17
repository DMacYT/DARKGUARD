from __future__ import annotations

import hashlib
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
        value = json.loads(DATA.read_text(encoding="utf-8")) if DATA.exists() else []
        return value if isinstance(value, list) else []
    except (OSError, json.JSONDecodeError):
        return []


def _save(items: list[dict]) -> None:
    ROOT.mkdir(parents=True, exist_ok=True)
    temp = DATA.with_suffix(".tmp")
    temp.write_text(json.dumps(items, indent=2), encoding="utf-8")
    temp.replace(DATA)


def _stored_file(item: dict) -> Path:
    raw = item.get("stored_path")
    if not isinstance(raw, str) or not raw:
        raise ValueError("Invalid quarantine record")
    candidate = Path(raw)
    if candidate.is_symlink():
        raise ValueError("Quarantine storage cannot be a symbolic link")
    resolved_root = ROOT.resolve()
    resolved = candidate.resolve(strict=False)
    if resolved.parent != resolved_root or not resolved.name.endswith(".quarantined"):
        raise ValueError("Quarantine record points outside the managed storage")
    return resolved


def list_items() -> list[dict]:
    return _load()


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def quarantine_file(source: str | Path, expected_sha256: str | None = None) -> dict:
    candidate = Path(source).expanduser()
    if candidate.is_symlink():
        raise ValueError("Symbolic links cannot be quarantined")
    path = candidate.resolve(strict=True)
    if not path.is_file():
        raise ValueError("Only regular files can be quarantined")
    if expected_sha256 is not None:
        actual_sha256 = _sha256(path)
        if actual_sha256.casefold() != expected_sha256.casefold():
            raise ValueError("File changed after scanning; scan it again before quarantining")
    else:
        actual_sha256 = _sha256(path)
    ROOT.mkdir(parents=True, exist_ok=True)
    item_id = uuid.uuid4().hex
    stored = ROOT / f"{item_id}.quarantined"
    original_name = path.name
    shutil.move(str(path), str(stored))
    if _sha256(stored) != actual_sha256:
        try:
            if not path.exists():
                shutil.move(str(stored), str(path))
        finally:
            raise OSError("Quarantined copy failed its SHA-256 integrity check")
    item = {
        "id": item_id,
        "original_path": str(path),
        "original_name": original_name,
        "stored_path": str(stored),
        "quarantined_at": datetime.now(timezone.utc).isoformat(),
        "sha256": actual_sha256,
    }
    items = _load()
    items.append(item)
    _save(items)
    return item


def restore_file(item_id: str) -> Path:
    items = _load()
    item = next((entry for entry in items if entry.get("id") == item_id), None)
    if not item:
        raise KeyError("Quarantine item not found")
    stored = _stored_file(item)
    original_raw = item.get("original_path")
    if not isinstance(original_raw, str) or not original_raw:
        raise ValueError("Invalid original file path in quarantine record")
    original = Path(original_raw)
    if not stored.is_file():
        raise FileNotFoundError(stored)
    if original.exists() or original.is_symlink():
        raise FileExistsError(f"Restore destination already exists: {original}")
    original.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(stored), str(original))
    _save([entry for entry in items if entry.get("id") != item_id])
    return original


def delete_item(item_id: str) -> None:
    items = _load()
    item = next((entry for entry in items if entry.get("id") == item_id), None)
    if not item:
        raise KeyError("Quarantine item not found")
    stored = _stored_file(item)
    if stored.exists():
        if not stored.is_file():
            raise ValueError("Quarantine entry is not a regular file")
        stored.unlink()
    _save([entry for entry in items if entry.get("id") != item_id])
