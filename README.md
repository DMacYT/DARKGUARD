# DARKGUARD

**Advanced PC Security for Windows 10/11**

DARKGUARD is an experimental desktop security project focused on local file inspection and user-controlled response actions.

> **Development build:** DARKGUARD is an early MVP, not a certified antivirus and not a replacement for Microsoft Defender. Keep Windows Security and Windows Firewall enabled. A clean scan does not prove that a device is malware-free.

## First release — v0.1.0

This is the first public MVP release. It provides local file scanning, manually controlled quarantine, a read-only process viewer, local activity history, and an experimental folder watcher. It is not a replacement for Microsoft Defender.

## Current features

- Quick scan of the current user's home directory.
- Full user scan of existing Desktop, Downloads, and Documents folders.
- Custom folder scan.
- SHA-256 hashing and streaming EICAR test-signature detection.
- Conservative heuristics for executable files disguised with common document/image extensions and executables in temporary folders.
- Explicit, user-confirmed quarantine, restore, and permanent deletion.
- Local JSONL activity history.
- Read-only process list with CPU and memory information.
- Optional folder watcher based on watchdog. It sends notifications for newly created or moved files; it is experimental and is **not** real-time on-access protection.
- Dark graphite and crimson interface.

## Requirements

- Windows 10 or Windows 11
- Python 3.11 or newer

## Run from source

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

If PowerShell blocks activation:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

## Windows installer

The Inno Setup script is in `installer/DARKGUARD.iss`. The GitHub Actions workflow builds a portable application folder and a Windows installer after the test job succeeds. The installer lets you choose a destination directory (including another drive), creates the application folder, and offers optional Desktop and Start menu shortcuts.

Open **Actions → Build DARKGUARD** to see the latest build and download the `DARKGUARD-Windows` artifact when a run succeeds.

## Safe testing

Use the harmless EICAR anti-malware test file from [eicar.org](https://www.eicar.org/) to verify signature detection. Do not download or execute real malware for testing.

## Safety and limitations

- Findings marked suspicious are heuristic warnings, not confirmed malware verdicts.
- Files are not automatically quarantined or deleted.
- Quarantine data is stored locally under `%LOCALAPPDATA%\DARKGUARD\Quarantine`.
- Restore only files you trust.
- The folder watcher can miss activity and does not intercept file access.
- No kernel driver, boot-time protection, cloud reputation service, or automatic signature-update service is implemented yet.

## Project layout

- `darkguard/engine.py` — file inspection and detection rules
- `darkguard/quarantine.py` — quarantine, restore, and delete operations
- `darkguard/history.py` — local activity history
- `darkguard/monitor.py` — experimental folder watcher
- `darkguard/system_info.py` — system metrics and process information
- `darkguard/ui.py` — desktop interface
- `tests/` — automated tests

## License

MIT. See [LICENSE](LICENSE).
