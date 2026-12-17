from __future__ import annotations

import os
import subprocess
from pathlib import Path


def signature_status(path: str) -> dict:
    """Read Authenticode signature status using Windows PowerShell; never executes target."""
    if os.name != "nt":
        return {"status": "unavailable", "signer": "", "message": "Authenticode inspection is Windows-only."}
    script = "$s=Get-AuthenticodeSignature -LiteralPath $args[0]; [pscustomobject]@{Status=[string]$s.Status;Signer=[string]$s.SignerCertificate.Subject;Message=[string]$s.StatusMessage} | ConvertTo-Json -Compress"
    try:
        result = subprocess.run(
            ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", script, path],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            timeout=12, check=False, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        if result.returncode != 0 or not result.stdout.strip():
            return {"status": "error", "signer": "", "message": result.stderr.strip() or "PowerShell signature query failed."}
        import json
        data = json.loads(result.stdout)
        return {"status": data.get("Status", "Unknown"), "signer": data.get("Signer", ""), "message": data.get("Message", "")}
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        return {"status": "error", "signer": "", "message": str(exc)}


def defender_status() -> dict:
    if os.name != "nt":
        return {"available": False, "message": "Windows only"}
    command = "Get-MpComputerStatus | Select-Object AMServiceEnabled,AntivirusEnabled,RealTimeProtectionEnabled,AntivirusSignatureLastUpdated | ConvertTo-Json -Compress"
    try:
        result = subprocess.run(
            ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", command],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            timeout=15, check=False, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        if result.returncode != 0 or not result.stdout.strip():
            return {"available": False, "message": result.stderr.strip() or "Defender status unavailable"}
        import json
        return {"available": True, **json.loads(result.stdout)}
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        return {"available": False, "message": str(exc)}
