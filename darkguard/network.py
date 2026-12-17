from __future__ import annotations

import psutil


def connections() -> list[dict]:
    rows = []
    try:
        items = psutil.net_connections(kind="inet")
    except (psutil.AccessDenied, OSError):
        return []
    for conn in items:
        if not conn.laddr and not conn.raddr:
            continue
        try:
            name = psutil.Process(conn.pid).name() if conn.pid else "System / unknown"
        except (psutil.Error, OSError):
            name = "Unknown"
        rows.append({
            "pid": conn.pid or 0, "process": name,
            "local": f"{conn.laddr.ip}:{conn.laddr.port}" if conn.laddr else "—",
            "remote": f"{conn.raddr.ip}:{conn.raddr.port}" if conn.raddr else "—",
            "status": conn.status or "—", "family": str(conn.family),
            "type": str(conn.type),
        })
    return sorted(rows, key=lambda row: (row["process"].casefold(), row["pid"]))
