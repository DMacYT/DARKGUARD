from __future__ import annotations

import psutil


def metrics() -> dict:
    return {"cpu": psutil.cpu_percent(interval=0.15), "memory": psutil.virtual_memory().percent,
            "processes": len(psutil.pids())}


def processes(limit: int = 250) -> list[dict]:
    rows = []
    for proc in psutil.process_iter(["pid", "name", "username", "cpu_percent", "memory_info", "exe"]):
        try:
            info = proc.info
            memory = info.get("memory_info")
            rows.append({"pid": info.get("pid"), "name": info.get("name") or "Unknown",
                         "user": info.get("username") or "—", "cpu": info.get("cpu_percent") or 0.0,
                         "memory": memory.rss if memory else 0, "exe": info.get("exe") or ""})
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            continue
    return sorted(rows, key=lambda row: row["memory"], reverse=True)[:limit]
