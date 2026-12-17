from __future__ import annotations

import html
from datetime import datetime, timezone
from pathlib import Path


def export_html_report(events: list[dict], destination: str | Path):
    rows = []
    for event in events:
        timestamp = html.escape(str(event.get("timestamp", "")))
        kind = html.escape(str(event.get("type", "event")))
        details = html.escape(str(event))
        rows.append(f"<tr><td>{timestamp}</td><td>{kind}</td><td><pre>{details}</pre></td></tr>")
    generated = datetime.now(timezone.utc).isoformat()
    document = """<!doctype html><html><head><meta charset="utf-8">
<title>DARKGUARD Security Report</title><style>
body{font:14px Segoe UI,Arial;background:#101115;color:#e8eaf0;margin:32px}
h1{color:#e23b45}table{border-collapse:collapse;width:100%}
td,th{border:1px solid #343741;padding:10px;text-align:left;vertical-align:top}
th{background:#22252e}pre{white-space:pre-wrap;overflow-wrap:anywhere;margin:0}
small{color:#9a9eaa}</style></head><body>
<h1>DARKGUARD Security Report</h1><small>Generated """ + html.escape(generated) + """ UTC</small>
<table><thead><tr><th>Timestamp</th><th>Event</th><th>Details</th></tr></thead><tbody>
""" + "".join(rows) + """</tbody></table></body></html>"""
    target = Path(destination)
    target.write_text(document, encoding="utf-8")
    return target
