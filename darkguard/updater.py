from __future__ import annotations

import json
import urllib.error
import urllib.request

RELEASES_API = "https://api.github.com/repos/DMacYT/DARKGUARD/releases/latest"
RELEASES_PAGE = "https://github.com/DMacYT/DARKGUARD/releases"


def latest_release(timeout: int = 12):
    request = urllib.request.Request(RELEASES_API, headers={"Accept": "application/vnd.github+json", "User-Agent": "DARKGUARD-Updater"})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            data = json.loads(response.read(1024 * 1024).decode("utf-8"))
        return {"status": "found", "tag": data.get("tag_name", ""), "name": data.get("name", ""), "url": data.get("html_url", RELEASES_PAGE), "assets": [{"name": a.get("name", ""), "url": a.get("browser_download_url", "")} for a in data.get("assets", [])]}
    except urllib.error.HTTPError as exc:
        return {"status": "error", "message": f"GitHub returned HTTP {exc.code}", "url": RELEASES_PAGE}
    except (OSError, ValueError) as exc:
        return {"status": "error", "message": str(exc), "url": RELEASES_PAGE}
