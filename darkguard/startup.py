from __future__ import annotations

import os
import json
from pathlib import Path

BACKUP = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "DARKGUARD" / "startup-disabled.json"
_SEP = chr(92)
_RUN_PATH = _SEP.join(("Software", "Microsoft", "Windows", "CurrentVersion", "Run"))
_RUN_ONCE_PATH = _SEP.join(("Software", "Microsoft", "Windows", "CurrentVersion", "RunOnce"))
RUN_KEYS = (
    (_RUN_PATH, "HKCU"),
    (_RUN_ONCE_PATH, "HKCU"),
    (_RUN_PATH, "HKLM"),
    (_RUN_ONCE_PATH, "HKLM"),
)


def entries() -> list[dict]:
    if os.name != "nt":
        return []
    import winreg
    result = []
    for hive_name, hive in (("HKCU", winreg.HKEY_CURRENT_USER), ("HKLM", winreg.HKEY_LOCAL_MACHINE)):
        for key_path, _ in RUN_KEYS:
            if _ != hive_name:
                continue
            try:
                with winreg.OpenKey(hive, key_path) as key:
                    count = winreg.QueryInfoKey(key)[1]
                    for index in range(count):
                        name, value, value_kind = winreg.EnumValue(key, index)
                        result.append({"name": name, "command": str(value), "location": f"{hive_name}\\{key_path}", "kind": "Registry Run", "registry_type": value_kind})
            except OSError:
                pass
    folders = [
        Path(os.environ.get("APPDATA", "")) / "Microsoft/Windows/Start Menu/Programs/Startup",
        Path(os.environ.get("ProgramData", "C:/ProgramData")) / "Microsoft/Windows/Start Menu/Programs/Startup",
    ]
    for folder in folders:
        try:
            for item in folder.iterdir():
                result.append({"name": item.name, "command": str(item), "location": str(folder), "kind": "Startup folder"})
        except OSError:
            pass
    return result


def disabled_entries() -> list[dict]:
    try:
        data = json.loads(BACKUP.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except (OSError, json.JSONDecodeError):
        return []


def disable_registry_entry(entry: dict) -> None:
    if os.name != "nt" or entry.get("kind") != "Registry Run":
        raise RuntimeError("Only registry Run entries can be disabled by this action.")
    import winreg
    hive_name, key_path = entry["location"].split("\\", 1)
    hive = winreg.HKEY_CURRENT_USER if hive_name == "HKCU" else winreg.HKEY_LOCAL_MACHINE
    with winreg.OpenKey(hive, key_path, 0, winreg.KEY_QUERY_VALUE | winreg.KEY_SET_VALUE) as key:
        current, value_kind = winreg.QueryValueEx(key, entry["name"])
        if str(current) != entry["command"] or value_kind != entry.get("registry_type", value_kind):
            raise RuntimeError("Startup entry changed since it was listed. Refresh and try again.")
        winreg.DeleteValue(key, entry["name"])
    saved = disabled_entries()
    saved.append({"name": entry["name"], "command": entry["command"], "location": entry["location"], "kind": entry["kind"], "registry_type": value_kind})
    BACKUP.parent.mkdir(parents=True, exist_ok=True)
    BACKUP.write_text(json.dumps(saved, indent=2), encoding="utf-8")


def restore_registry_entry(entry: dict) -> None:
    if os.name != "nt" or entry.get("kind") != "Registry Run":
        raise RuntimeError("Unsupported startup backup.")
    import winreg
    hive_name, key_path = entry["location"].split("\\", 1)
    hive = winreg.HKEY_CURRENT_USER if hive_name == "HKCU" else winreg.HKEY_LOCAL_MACHINE
    with winreg.CreateKeyEx(hive, key_path, 0, winreg.KEY_SET_VALUE) as key:
        winreg.SetValueEx(key, entry["name"], 0, entry.get("registry_type", winreg.REG_SZ), entry["command"])
    saved = disabled_entries()
    saved = [x for x in saved if not (x["name"] == entry["name"] and x["location"] == entry["location"])]
    BACKUP.parent.mkdir(parents=True, exist_ok=True)
    BACKUP.write_text(json.dumps(saved, indent=2), encoding="utf-8")
