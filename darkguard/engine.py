from __future__ import annotations

import hashlib
import os
from pathlib import Path
from typing import Callable, Iterable

EICAR_MARKER = b"X5O!P%@AP[4\\PZX54(P^)7CC)7}$EICAR-STANDARD-ANTIVIRUS-TEST-FILE!$H+H*"
EXECUTABLE_SUFFIXES = {".exe", ".dll", ".scr", ".com", ".bat", ".cmd", ".ps1", ".vbs", ".js", ".msi"}
DOUBLE_SUFFIXES = {".pdf.exe", ".doc.exe", ".docx.exe", ".jpg.exe", ".png.exe", ".txt.exe", ".xlsx.exe"}


def sha256_file(path: Path, chunk_size: int = 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


def inspect_file(path: Path) -> dict:
    """Inspect one file. Heuristic findings are explicitly marked as suspicious, not confirmed malware."""
    result = {"path": str(path), "status": "clean", "reason": "No included detection rule matched", "sha256": None, "size": 0}
    try:
        if not path.is_file() or path.is_symlink():
            result.update(status="skipped", reason="Not a regular file")
            return result
        stat = path.stat()
        result["size"] = stat.st_size
        result["sha256"] = sha256_file(path)
        with path.open("rb") as stream:
            head = stream.read(1024 * 1024)
        if EICAR_MARKER in head:
            result.update(status="threat", reason="EICAR antivirus test signature")
            return result
        lower_name = path.name.lower()
        if any(lower_name.endswith(suffix) for suffix in DOUBLE_SUFFIXES):
            result.update(status="suspicious", reason="Executable file disguised with a document or image extension")
            return result
        suffix = path.suffix.lower()
        temp_roots = {Path(os.environ.get("TEMP", "C:/Windows/Temp")), Path(os.environ.get("TMP", "C:/Windows/Temp"))}
        try:
            in_temp = any(root.resolve() in path.resolve().parents for root in temp_roots if root.exists())
        except OSError:
            in_temp = False
        if suffix in EXECUTABLE_SUFFIXES and in_temp:
            result.update(status="suspicious", reason="Executable located in a temporary directory")
        return result
    except (PermissionError, OSError) as exc:
        result.update(status="error", reason=f"Could not read file: {exc}")
        return result


def iter_files(target: Path) -> Iterable[Path]:
    if target.is_file():
        yield target
        return
    if not target.is_dir():
        return
    for root, dirs, names in os.walk(target, followlinks=False):
        dirs[:] = [d for d in dirs if d not in {"$Recycle.Bin", "System Volume Information", ".git", ".venv", "venv"}]
        for name in names:
            candidate = Path(root) / name
            if not candidate.is_symlink():
                yield candidate


def scan_path(target: Path, progress: Callable[[int, str], None] | None = None) -> list[dict]:
    findings = []
    for index, path in enumerate(iter_files(target), start=1):
        result = inspect_file(path)
        if result["status"] in {"threat", "suspicious", "error"}:
            findings.append(result)
        if progress:
            progress(index, str(path))
    return findings
