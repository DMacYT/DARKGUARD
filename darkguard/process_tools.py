from __future__ import annotations

import psutil


def process_tree():
    rows = []
    for proc in psutil.process_iter(["pid", "ppid", "name", "username", "exe", "cmdline", "status"]):
        try:
            info = proc.info
            rows.append({
                "pid": info.get("pid"), "ppid": info.get("ppid"),
                "name": info.get("name") or "Unknown",
                "user": info.get("username") or "",
                "path": info.get("exe") or "",
                "command": " ".join(info.get("cmdline") or []),
                "status": info.get("status") or "",
            })
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            continue
    return rows


def loaded_modules(pid: int):
    """Best-effort memory map inventory; permissions and platform support vary."""
    try:
        proc = psutil.Process(int(pid))
        rows = []
        for item in proc.memory_maps(grouped=True):
            path = getattr(item, "path", "") or ""
            if path and (path.lower().endswith((".dll", ".so", ".dylib")) or path.startswith("\\\\")):
                rows.append({"path": path, "rss": int(getattr(item, "rss", 0) or 0)})
        return rows, ""
    except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.Error, OSError) as exc:
        return [], str(exc)
