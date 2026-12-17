# DARKGUARD

**A lightweight, local-first security utility for Windows 10 and Windows 11.**

DARKGUARD is an experimental desktop application for inspecting files, reviewing running processes, and managing suspicious items with explicit user control. It is currently in **early alpha**.

> [!WARNING]
> **DARKGUARD is not a certified antivirus and does not replace Microsoft Defender or another reputable security product.** Keep Microsoft Defender, Windows Security, and Windows Firewall enabled. A clean DARKGUARD scan does not prove that a system is malware-free.

[![Build DARKGUARD](https://github.com/DMacYT/DARKGUARD/actions/workflows/build.yml/badge.svg?branch=main)](https://github.com/DMacYT/DARKGUARD/actions/workflows/build.yml)

## Alpha status

- **Current version:** 0.1.0
- **Release channel:** Alpha
- **Platform:** Windows 10 / 11
- **Project status:** Experimental MVP

The first alpha focuses on core local workflows: file scanning, transparent scan results, manually controlled quarantine, process inspection, and a searchable activity log. Expect missing features, rough edges, and possible bugs. Back up important data before testing.

## Features

### File scanning
- Quick scan of the current user's home directory.
- Full user-folder scan of available Desktop, Downloads, and Documents locations.
- Scan a folder selected by the user.
- SHA-256 hashes for inspected files.
- Streaming detection of the harmless EICAR test signature.
- Conservative heuristics for suspicious executable extensions and executable files in temporary locations.
- Scan progress and error reporting.

### Quarantine
- Review detections before taking action.
- Move selected items to a local quarantine.
- Restore quarantined files.
- Permanently delete quarantined items only through an explicit user action.
- Local quarantine storage under `%LOCALAPPDATA%\\DARKGUARD\\Quarantine`.

### Process monitor
- View running processes.
- Search by process name, PID, or executable path.
- Review available CPU, memory, user, and path information.
- Read-only inspection: DARKGUARD does not terminate processes.

### Activity history
- Local JSONL event history.
- Search and filter recorded activity.
- Review recent scan and quarantine actions.

### Experimental folder watcher
- Optional monitoring for file creation, modification, and move events.
- Uses the watchdog library.
- This feature is experimental and can miss events. It does **not** intercept file access or provide real-time/on-access malware protection.

## Getting DARKGUARD

### Windows alpha build

1. Open the [GitHub Actions builds](https://github.com/DMacYT/DARKGUARD/actions/workflows/build.yml).
2. Select the latest successful run on the `main` branch.
3. In **Artifacts**, download `DARKGUARD-Windows`.
4. Extract the ZIP archive.
5. Run the installer if included, or launch the portable application from the extracted build folder.

The Actions artifact is a CI build and may expire. Check the repository's [Releases](https://github.com/DMacYT/DARKGUARD/releases) page for a published version. Do not assume an Actions artifact is a permanent release.

### Run from source

Requirements:
- Windows 10 or Windows 11
- Python 3.11 or newer

PowerShell:

```powershell
git clone https://github.com/DMacYT/DARKGUARD.git
cd DARKGUARD
py -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py
```

If PowerShell blocks virtual-environment activation:

```powershell
.\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt
.\\.venv\\Scripts\\python.exe main.py
```

## Safe testing

Use the official, harmless [EICAR anti-malware test file](https://www.eicar.org/download-anti-malware-testfile/) to verify signature detection. Follow the EICAR site's instructions. **Do not download, create, or execute real malware for testing.**

## Security model and limitations

DARKGUARD is designed to keep response actions under the user's control.

- Detection results are advisory. Heuristic findings are not confirmed malware verdicts.
- Files are not automatically quarantined, modified, or deleted.
- Review a file and its origin before restoring or deleting it.
- The folder watcher is not a security boundary and may miss activity.
- There is currently no kernel driver, boot-time protection, cloud reputation service, automatic signature-update service, or comprehensive real-time protection.
- Process information is read-only.
- The application has not undergone an independent security audit or antivirus certification.

For continuous protection, leave Microsoft Defender real-time protection enabled. Avoid running unknown files, even if DARKGUARD reports no findings.

## Development

Run the automated tests:

```powershell
python -m pip install -r requirements.txt pytest
python -m pytest -q
```

The GitHub Actions workflow runs the test suite and, after tests pass, builds the Windows application and Inno Setup installer.

### Project structure

| Path | Purpose |
| --- | --- |
| `main.py` | Application entry point |
| `darkguard/engine.py` | File inspection and detection rules |
| `darkguard/quarantine.py` | Quarantine, restore, and delete operations |
| `darkguard/history.py` | Local activity history |
| `darkguard/monitor.py` | Experimental folder watcher |
| `darkguard/system_info.py` | System metrics and process information |
| `darkguard/ui.py` | Desktop interface |
| `tests/` | Automated tests |
| `installer/DARKGUARD.iss` | Windows installer definition |
| `.github/workflows/build.yml` | CI tests and Windows build |

## Roadmap

Planned areas of work (not implemented unless listed in Features):
- Improve scan reliability, progress reporting, and error handling.
- Expand automated tests for file handling and quarantine edge cases.
- Improve watcher event handling and reduce duplicate notifications.
- Add clearer explanations for detections and scan outcomes.
- Improve accessibility, localization, and release documentation.

## Contributing and bug reports

Bug reports and feature suggestions are welcome through [GitHub Issues](https://github.com/DMacYT/DARKGUARD/issues). Include your Windows version, DARKGUARD version, steps to reproduce, and relevant application logs. **Never attach malware samples, passwords, personal documents, or other sensitive files.**

## License

MIT. See [LICENSE](LICENSE).


## Administrator permissions and threat handling

On Windows, DARKGUARD requests administrator access at startup through the standard UAC prompt. The app does not silently elevate itself.

When a scan reports a **confirmed threat** under the signatures currently implemented, DARKGUARD asks before moving the affected file into quarantine. Files marked only **suspicious** are never automatically quarantined. Quarantine isolates files and allows review; permanent deletion remains a separate, explicit action from the Quarantine page.

Important: the current detection engine is an early MVP with a built-in EICAR test signature and basic heuristics. It cannot reliably identify arbitrary malware or decide whether installed software or running processes are malicious. A clean scan is not proof that a PC is safe. Keep Microsoft Defender enabled.
