from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path


def _is_windows() -> bool:
    return os.name == "nt"


def find_mpcmdrun() -> Path | None:
    """Find the newest installed Microsoft Defender command-line scanner."""
    if not _is_windows():
        return None

    candidates: list[Path] = []
    program_data = Path(os.environ.get("ProgramData", r"C:\\ProgramData"))
    platform_dir = program_data / "Microsoft" / "Windows Defender" / "Platform"
    if platform_dir.is_dir():
        version_dirs = [p for p in platform_dir.iterdir() if p.is_dir()]
        version_dirs.sort(
            key=lambda p: tuple(int(part) for part in re.findall(r"\\d+", p.name)),
            reverse=True,
        )
        candidates.extend(p / "MpCmdRun.exe" for p in version_dirs)

    program_files = Path(os.environ.get("ProgramFiles", r"C:\\Program Files"))
    candidates.append(program_files / "Windows Defender" / "MpCmdRun.exe")

    return next((p for p in candidates if p.is_file()), None)


def scan_with_defender(target: str | Path, timeout: int = 1800) -> dict:
    """Run a custom Microsoft Defender scan without requesting remediation.

    Exit code 0 means no malware was found or the scan completed successfully.
    Exit code 2 can mean malware was found, user action is required, or a scan
    error occurred; it must therefore be reviewed rather than treated as proof.
    """
    target_path = Path(target)
    if os.name != "nt":
        return {
            "engine": "Microsoft Defender",
            "status": "unavailable",
            "target": str(target_path),
            "returncode": None,
            "output": "Microsoft Defender integration is available on Windows only.",
        }

    scanner = find_mpcmdrun()
    if scanner is None:
        return {
            "engine": "Microsoft Defender",
            "status": "unavailable",
            "target": str(target_path),
            "returncode": None,
            "output": "MpCmdRun.exe was not found. Check that Microsoft Defender Antivirus is installed and enabled.",
        }

    if not target_path.exists():
        return {
            "engine": "Microsoft Defender",
            "status": "error",
            "target": str(target_path),
            "returncode": None,
            "output": "The scan target does not exist.",
        }

    command = [
        str(scanner),
        "-Scan",
        "-ScanType",
        "3",
        "-File",
        str(target_path.resolve()),
        "-DisableRemediation",
    ]
    try:
        completed = subprocess.run(
            command,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            check=False,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        output = "\\n".join(part.strip() for part in (completed.stdout, completed.stderr) if part.strip())
        if completed.returncode == 0:
            status = "completed"
        elif completed.returncode == 2:
            status = "review"
        else:
            status = "error"
        return {
            "engine": "Microsoft Defender",
            "status": status,
            "target": str(target_path),
            "returncode": completed.returncode,
            "output": output or "Microsoft Defender returned no textual output.",
        }
    except subprocess.TimeoutExpired:
        return {
            "engine": "Microsoft Defender",
            "status": "error",
            "target": str(target_path),
            "returncode": None,
            "output": f"Microsoft Defender scan timed out after {timeout} seconds.",
        }
    except OSError as exc:
        return {
            "engine": "Microsoft Defender",
            "status": "error",
            "target": str(target_path),
            "returncode": None,
            "output": f"Could not start Microsoft Defender: {exc}",
        }
