from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

def _powershell_json(script: str, timeout: int = 20):
    if os.name != "nt":
        return None, "Windows only"
    try:
        result = subprocess.run(
            ["powershell.exe", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", script],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            timeout=timeout, check=False,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        if result.returncode:
            return None, result.stderr.strip() or "PowerShell query failed"
        raw = result.stdout.strip()
        if not raw:
            return [], ""
        value = json.loads(raw)
        return value if isinstance(value, list) else [value], ""
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        return None, str(exc)


def scheduled_tasks():
    script = "Get-ScheduledTask | Where-Object {$_.State -ne 'Disabled'} | ForEach-Object { [pscustomobject]@{Name=$_.TaskName;Path=$_.TaskPath;State=[string]$_.State;Author=$_.Author;Actions=(($_.Actions | ForEach-Object { $_.Execute + ' ' + $_.Arguments }) -join '; ')} } | ConvertTo-Json -Depth 4 -Compress"
    rows, error = _powershell_json(script, 30)
    return rows or [], error


def services():
    script = "Get-CimInstance Win32_Service | Where-Object {$_.StartMode -eq 'Auto'} | Select-Object Name,DisplayName,State,StartMode,StartName,PathName | ConvertTo-Json -Compress"
    rows, error = _powershell_json(script, 30)
    return rows or [], error


def firewall_profiles():
    script = "Get-NetFirewallProfile | Select-Object Name,Enabled,DefaultInboundAction,DefaultOutboundAction | ConvertTo-Json -Compress"
    rows, error = _powershell_json(script, 20)
    return rows or [], error


def usb_devices():
    script = "Get-PnpDevice -PresentOnly | Where-Object {$_.InstanceId -like 'USB*' -or $_.Class -eq 'USB'} | Select-Object Status,Class,FriendlyName,InstanceId | ConvertTo-Json -Compress"
    rows, error = _powershell_json(script, 25)
    return rows or [], error


def browser_extensions():
    roots = {
        "Chrome": Path(os.environ.get("LOCALAPPDATA", "")) / "Google/Chrome/User Data",
        "Edge": Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft/Edge/User Data",
        "Brave": Path(os.environ.get("LOCALAPPDATA", "")) / "BraveSoftware/Brave-Browser/User Data",
        "Firefox": Path(os.environ.get("APPDATA", "")) / "Mozilla/Firefox/Profiles",
    }
    found = []
    for browser, root in roots.items():
        if not root.is_dir():
            continue
        if browser == "Firefox":
            profiles = list(root.glob("*.default*"))
            for profile in profiles:
                for manifest in profile.glob("extensions/*.json"):
                    try:
                        data = json.loads(manifest.read_text(encoding="utf-8"))
                        found.append({"browser": browser, "profile": profile.name, "name": data.get("name", manifest.stem), "version": data.get("version", ""), "path": str(manifest)})
                    except (OSError, json.JSONDecodeError):
                        continue
            continue
        for profile in root.iterdir():
            if not profile.is_dir() or (profile.name != "Default" and not profile.name.startswith("Profile ")):
                continue
            ext_root = profile / "Extensions"
            if not ext_root.is_dir():
                continue
            for extension in ext_root.iterdir():
                if not extension.is_dir():
                    continue
                versions = sorted((p for p in extension.iterdir() if p.is_dir()), reverse=True)
                if not versions:
                    continue
                manifest = versions[0] / "manifest.json"
                try:
                    data = json.loads(manifest.read_text(encoding="utf-8"))
                    found.append({"browser": browser, "profile": profile.name, "name": data.get("name", extension.name), "version": data.get("version", ""), "path": str(manifest)})
                except (OSError, json.JSONDecodeError):
                    continue
    return found


def open_windows_settings(uri: str) -> bool:
    if os.name != "nt" or not uri.startswith("ms-settings:"):
        return False
    try:
        os.startfile(uri)
        return True
    except OSError:
        return False
