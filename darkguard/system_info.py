from __future__ import annotations

import os
import subprocess
import shutil
import psutil
from pathlib import Path


def metrics() -> dict:
    return {"cpu": psutil.cpu_percent(interval=0.15), "memory": psutil.virtual_memory().percent,
            "processes": len(psutil.pids())}


def _gpu_process_memory() -> tuple[float | None, dict[int, int]]:
    """Best-effort NVIDIA telemetry. Per-process values are VRAM, not GPU utilization."""
    if not shutil.which("nvidia-smi"):
        return None, {}
    try:
        total = subprocess.run(
            ["nvidia-smi", "--query-gpu=utilization.gpu", "--format=csv,noheader,nounits"],
            capture_output=True, text=True, timeout=2, check=False,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        values = [float(line.strip().split()[0]) for line in total.stdout.splitlines() if line.strip()]
        gpu_total = max(values) if values else None
        used = subprocess.run(
            ["nvidia-smi", "--query-compute-apps=pid,used_memory", "--format=csv,noheader,nounits"],
            capture_output=True, text=True, timeout=2, check=False,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        per_pid: dict[int, int] = {}
        for line in used.stdout.splitlines():
            parts = [part.strip() for part in line.split(",")]
            if len(parts) == 2:
                try:
                    per_pid[int(parts[0])] = int(float(parts[1]) * 1024 * 1024)
                except ValueError:
                    pass
        return gpu_total, per_pid
    except (OSError, subprocess.SubprocessError, ValueError):
        return None, {}


def _process_risk(exe: str) -> tuple[str, str]:
    """Conservative review hints only; this is not malware detection."""
    if not exe:
        return "Unknown", "Executable path is unavailable"
    path = Path(exe)
    try:
        resolved = str(path.resolve()).casefold()
        temp_roots = [os.environ.get("TEMP", ""), os.environ.get("TMP", "")]
        if any(root and (resolved == str(Path(root).resolve()).casefold()
                         or str(Path(root).resolve()).casefold() in resolved)
               for root in temp_roots):
            return "REVIEW", "Executable is running from a temporary directory"
        if path.name.casefold().endswith((".pdf.exe", ".doc.exe", ".docx.exe", ".jpg.exe", ".png.exe")):
            return "REVIEW", "Executable uses a double file extension"
    except OSError:
        pass
    return "Normal", "No built-in process warning matched"


def processes(limit: int | None = None) -> list[dict]:
    rows = []
    cpu_count = max(1, psutil.cpu_count() or 1)
    overall_cpu = psutil.cpu_percent(interval=0.1)
    gpu_total, gpu_memory = _gpu_process_memory()
    attrs = ["pid", "name", "username", "cpu_percent", "memory_info",
             "memory_percent", "exe", "status", "num_threads", "create_time"]
    for proc in psutil.process_iter(attrs):
        try:
            info = proc.info
            memory = info.get("memory_info")
            exe = info.get("exe") or ""
            risk, reason = _process_risk(exe)
            rows.append({
                "pid": info.get("pid"), "name": info.get("name") or "Unknown",
                "user": info.get("username") or "—", "cpu": (max(0.0, 100.0 - overall_cpu) if info.get("pid") == 0 or (info.get("name") or "").casefold() == "system idle process" else min(100.0, max(0.0, float(info.get("cpu_percent") or 0) / cpu_count))),
                "memory": memory.rss if memory else 0,
                "memory_percent": float(info.get("memory_percent") or 0),
                "gpu_memory": gpu_memory.get(info.get("pid"), 0), "gpu_total": gpu_total,
                "exe": exe, "status": info.get("status") or "—",
                "threads": info.get("num_threads") or 0, "created": info.get("create_time"),
                "risk": risk, "risk_reason": reason,
            })
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            continue
    rows.sort(key=lambda row: row["cpu"], reverse=True)
    return rows[:limit] if limit else rows
