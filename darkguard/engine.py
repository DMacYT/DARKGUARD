from __future__ import annotations

import hashlib
import os
from pathlib import Path
from typing import Callable, Iterable

EICAR_MARKER = b"X5O!P%@AP[4\\PZX54(P^)7CC)7}$EICAR-STANDARD-ANTIVIRUS-TEST-FILE!$H+H*"
EXECUTABLE_SUFFIXES = {".exe", ".dll", ".scr", ".com", ".bat", ".cmd", ".ps1", ".vbs", ".js", ".msi"}
DOUBLE_SUFFIXES = {".pdf.exe", ".doc.exe", ".docx.exe", ".jpg.exe", ".png.exe", ".txt.exe", ".xlsx.exe"}


def _hash_and_check_eicar(path: Path, chunk_size: int = 64 * 1024) -> tuple[str, bool]:
    """Hash a file and detect EICAR in one streaming pass."""
    digest = hashlib.sha256()
    overlap = b""
    found = False
    with path.open("rb") as stream:
        while chunk := stream.read(chunk_size):
            digest.update(chunk)
            if not found:
                data = overlap + chunk
                found = EICAR_MARKER in data
                overlap = data[-(len(EICAR_MARKER) - 1):]
    return digest.hexdigest(), found


def sha256_file(path: Path, chunk_size: int = 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _contains_eicar(path: Path, chunk_size: int = 64 * 1024) -> bool:
    overlap = b""
    with path.open("rb") as stream:
        while chunk := stream.read(chunk_size):
            data = overlap + chunk
            if EICAR_MARKER in data:
                return True
            overlap = data[-(len(EICAR_MARKER) - 1):]
    return False


def inspect_file(path: Path) -> dict:
    """Inspect one file. Heuristic findings are suspicious, not confirmed malware."""
    result = {"path": str(path), "status": "clean", "reason": "No included detection rule matched", "sha256": None, "size": 0}
    try:
        if path.is_symlink():
            result.update(status="skipped", reason="Symbolic links are not scanned")
            return result
        if not path.exists():
            result.update(status="error", reason="File does not exist")
            return result
        if not path.is_file():
            result.update(status="skipped", reason="Not a regular file")
            return result
        result["size"] = path.stat().st_size
        result["sha256"], eicar_found = _hash_and_check_eicar(path)
        if eicar_found:
            result.update(status="threat", reason="EICAR antivirus test signature")
            return result
        lower_name = path.name.lower()
        if any(lower_name.endswith(suffix) for suffix in DOUBLE_SUFFIXES):
            result.update(status="suspicious", reason="Executable file disguised with a document or image extension")
            return result
        suffix = path.suffix.lower()
        temp_roots = {Path(os.environ.get("TEMP", "C:/Windows/Temp")), Path(os.environ.get("TMP", "C:/Windows/Temp"))}
        try:
            resolved = path.resolve()
            in_temp = any(root.resolve() in resolved.parents for root in temp_roots if root.exists())
        except OSError:
            in_temp = False
        if suffix in EXECUTABLE_SUFFIXES and in_temp:
            result.update(status="suspicious", reason="Executable located in a temporary directory")
        return result
    except (PermissionError, OSError) as exc:
        result.update(status="error", reason=f"Could not read file: {exc}")
        return result


def iter_files(target: Path) -> Iterable[Path]:
    if target.is_symlink():
        return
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
