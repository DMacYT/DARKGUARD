from __future__ import annotations

import json
import os
import subprocess


def dns_cache():
    """Read the Windows DNS client cache. This is not per-process packet capture."""
    if os.name != "nt":
        return [], "Windows only"
    script = "Get-DnsClientCache | Select-Object Entry,Name,Type,Status,Data,TimeToLive | ConvertTo-Json -Compress"
    try:
        result = subprocess.run(
            ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", script],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            timeout=20, check=False,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        if result.returncode:
            return [], result.stderr.strip() or "Could not read DNS cache"
        if not result.stdout.strip():
            return [], ""
        value = json.loads(result.stdout)
        return (value if isinstance(value, list) else [value]), ""
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        return [], str(exc)
