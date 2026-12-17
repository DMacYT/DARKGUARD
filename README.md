# DARKGUARD

**Advanced PC Security — Windows 10/11**

DARKGUARD is an extensible desktop security project. This first development build provides a local file scanner, explicit quarantine actions, a scan history, and a basic process viewer.

> Development status: early MVP. It is not a replacement for Microsoft Defender or a certified antivirus. Keep Windows Security enabled. Detection is currently limited to the included EICAR test signature and conservative file heuristics; no cloud reputation or kernel-level protection is implemented.

## Features

- Quick, full, and user-selected folder scans.
- SHA-256 calculation and EICAR test-file detection.
- Conservative heuristics for suspicious double extensions and executable files in temporary/download locations.
- Explicit quarantine: nothing is automatically deleted or moved without user confirmation.
- Quarantine restore and permanent deletion from the quarantine screen.
- JSONL scan history.
- Process list using psutil.
- Optional file-creation monitoring using watchdog (experimental; not a substitute for on-access antivirus filtering).
- Dark graphite / crimson interface.

## Requirements

- Windows 10 or Windows 11
- Python 3.11+

## Windows installer\n\nThe repository includes an Inno Setup installer. The Windows GitHub Actions workflow builds `DARKGUARD-Setup-0.1.0.exe` after tests pass. The wizard lets you choose the destination directory (including another drive), creates the `DARKGUARD` folder automatically, and offers optional Desktop / Start menu shortcuts and post-install launch. The installer and application use the DARKGUARD shield branding.\n\n## Run from source

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

If PowerShell blocks activation, run `.venv\Scripts\python.exe -m pip install -r requirements.txt` and `.venv\Scripts\python.exe main.py`.

## EICAR test

Use the official EICAR anti-malware test file from eicar.org to verify detection. It is a harmless industry-standard test string, not malware. Do not use real malware for testing.

## Safety notes

- Scan results are advisory. A heuristic hit is not proof of malware.
- Quarantine is user-initiated and stores files under `%LOCALAPPDATA%\\DARKGUARD\\Quarantine` with a metadata record.
- Restore only files you trust.
- Real-time monitoring is an experimental user-mode watcher and can miss activity; it does not intercept file access.
- Keep Microsoft Defender real-time protection and Windows Firewall enabled.

## Project layout

- `darkguard/engine.py` — scanner and detection rules
- `darkguard/quarantine.py` — quarantine / restore / delete
- `darkguard/history.py` — local scan history
- `darkguard/monitor.py` — optional filesystem watcher
- `darkguard/system_info.py` — process and system metrics
- `darkguard/ui.py` — desktop interface
- `tests/` — unit tests

## License

MIT. See `LICENSE`.
