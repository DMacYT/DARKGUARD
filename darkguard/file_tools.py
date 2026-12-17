from __future__ import annotations

import hashlib
import os
from pathlib import Path

def analyze_folder(folder: str | Path, min_size: int = 100 * 1024 * 1024, max_files: int = 20000) -> dict:
    root = Path(folder).expanduser().resolve()
    if not root.is_dir():
        raise ValueError("Choose an existing folder")
    large = []
    candidates = {}
    scanned = 0
    errors = 0
    for current, dirs, names in os.walk(root, followlinks=False):
        dirs[:] = [d for d in dirs if d not in {"$Recycle.Bin", "System Volume Information", ".git", ".venv", "venv"}]
        for name in names:
            path = Path(current) / name
            try:
                if path.is_symlink() or not path.is_file():
                    continue
                size = path.stat().st_size
                scanned += 1
                if size >= min_size:
                    large.append({"path": str(path), "size": size})
                if size:
                    candidates.setdefault(size, []).append(path)
                if scanned >= max_files:
                    break
            except OSError:
                errors += 1
        if scanned >= max_files:
            break
    duplicates = []
    for size, paths in candidates.items():
        if len(paths) < 2:
            continue
        hashes = {}
        for path in paths:
            try:
                digest = hashlib.sha256()
                with path.open("rb") as stream:
                    for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                        digest.update(chunk)
                hashes.setdefault(digest.hexdigest(), []).append(str(path))
            except OSError:
                errors += 1
        for digest, matches in hashes.items():
            if len(matches) > 1:
                duplicates.append({"sha256": digest, "size": size, "paths": matches})
    return {
        "root": str(root), "files_scanned": scanned, "errors": errors,
        "truncated": scanned >= max_files,
        "large_files": sorted(large, key=lambda x: x["size"], reverse=True)[:200],
        "duplicates": duplicates,
    }
