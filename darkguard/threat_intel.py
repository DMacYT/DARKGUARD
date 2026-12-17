from __future__ import annotations

import hashlib
import json
import os
import urllib.error
import urllib.request
from pathlib import Path

API = "https://www.virustotal.com/api/v3/files/{}"


def file_sha256(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def lookup_hash(sha256: str, api_key: str | None = None, timeout: int = 15) -> dict:
    """Look up a hash only. Never uploads file contents."""
    key = (api_key or os.environ.get("DARKGUARD_VT_API_KEY", "")).strip()
    if not key:
        return {"status": "not_configured", "message": "Add a VirusTotal API key to enable hash lookups."}
    if len(sha256) != 64 or any(c not in "0123456789abcdefABCDEF" for c in sha256):
        return {"status": "error", "message": "Invalid SHA-256 value."}
    request = urllib.request.Request(API.format(sha256.lower()), headers={"x-apikey": key, "Accept": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            data = json.loads(response.read(2 * 1024 * 1024).decode("utf-8"))
        attrs = data.get("data", {}).get("attributes", {})
        stats = attrs.get("last_analysis_stats", {})
        return {
            "status": "found", "sha256": sha256.lower(),
            "malicious": int(stats.get("malicious", 0)),
            "suspicious": int(stats.get("suspicious", 0)),
            "undetected": int(stats.get("undetected", 0)),
            "harmless": int(stats.get("harmless", 0)),
            "reputation": attrs.get("reputation"),
            "permalink": "https://www.virustotal.com/gui/file/" + sha256.lower(),
            "message": "Community reputation only; results can be incomplete or incorrect.",
        }
    except urllib.error.HTTPError as exc:
        status = "rate_limited" if exc.code == 429 else "error"
        return {"status": status, "message": f"VirusTotal HTTP {exc.code}. Check API limits and key."}
    except (OSError, ValueError, KeyError) as exc:
        return {"status": "error", "message": str(exc)}
