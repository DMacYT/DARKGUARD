# DARKGUARD

**A lightweight, local-first Windows security utility.**

DARKGUARD is an experimental desktop application for scanning files, reviewing running processes, monitoring selected folders, and safely handling detected items. This is an **early alpha release (v0.1.0)**.

> [!WARNING]
> DARKGUARD is **not a certified antivirus** and does not replace Microsoft Defender. Its detection engine is limited and cannot reliably identify all malware. Keep Microsoft Defender real-time protection and Windows Firewall enabled. A clean scan does not mean your PC is malware-free.

[![Build DARKGUARD](https://github.com/DMacYT/DARKGUARD/actions/workflows/build.yml/badge.svg?branch=main)](https://github.com/DMacYT/DARKGUARD/actions/workflows/build.yml)

## Release information

| Item | Details |
| --- | --- |
| Version | **0.1.0 Alpha** |
| Platform | Windows 10 / Windows 11 (64-bit build) |
| License | MIT |
| Status | Experimental MVP |

This release provides the first usable version of DARKGUARD's local scanning, quarantine, process-inspection, and activity-history workflows. Features and detection coverage are still limited; bugs and incomplete functionality are expected.

## Features

### File scanner
- Quick scan of the current user's home directory.
- Full user-folder scan of available Desktop, Downloads, and Documents locations.
- Custom folder scanning.
- SHA-256 hashes and scan progress.
- Streaming detection of the harmless EICAR antivirus test signature.
- Basic heuristics for executable files disguised with document/image extensions and executables in temporary folders.
- Clear reporting of detections, skipped files, and scan errors.

### Threat handling and quarantine
- When a scan finds an item matching a **currently implemented threat signature**, DARKGUARD asks for your permission before moving it into quarantine.
- Only findings marked **THREAT** are included in this confirmation.
- Findings marked **SUSPICIOUS** are reported for manual review and are never automatically quarantined.
- Quarantine isolates files from their original locations.
- Restore files from quarantine or permanently delete quarantined items through a separate, explicit action.
- Quarantine data is stored locally in `%LOCALAPPDATA%\DARKGUARD\Quarantine`.

**Important:** In this alpha, the built-in confirmed-threat signature is EICAR, a harmless antivirus test pattern. Basic heuristics are not proof that a file is malicious. DARKGUARD does not yet identify arbitrary malware or malicious installed software reliably.

### Administrator access
- On Windows, DARKGUARD requests administrator privileges at startup using the standard Windows UAC prompt.
- If permission is denied or elevation fails, the application does not continue without the required privileges.
- DARKGUARD does not bypass UAC or elevate silently.

### Process monitor
- View running processes and search by process name, PID, or executable path.
- Review available CPU, memory, user, and executable-path information.
- Process inspection is read-only; DARKGUARD does not terminate processes.

### Activity history
- Local event history for scans and response actions.
- Search and filter recorded activity.

### Experimental folder watcher
- Optional monitoring for file creation, modification, and move events in a selected folder.
- Uses the Watchdog library.
- Experimental notifications only: it is not on-access protection and may miss events.

## Download and install

1. Open [DARKGUARD GitHub Actions](https://github.com/DMacYT/DARKGUARD/actions/workflows/build.yml).
2. Select the latest **successful** Windows build from the `main` branch.
3. Download the `DARKGUARD-Windows` artifact from the run's **Artifacts** section.
4. Extract the downloaded ZIP.
5. Run `DARKGUARD-Setup-0.1.0.exe` if the installer is included, or use the packaged application.
6. Approve the Windows UAC prompt when launching DARKGUARD if you want to continue with administrator privileges.

Actions artifacts are temporary CI downloads and may expire. For a permanent packaged release, check the [GitHub Releases](https://github.com/DMacYT/DARKGUARD/releases) page. A build artifact is not the same as a published GitHub Release.

## Run from source

### Requirements
- Windows 10 or Windows 11
- Python 3.11 or newer

### PowerShell

```powershell
git clone https://github.com/DMacYT/DARKGUARD.git
cd DARKGUARD
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py
```

If PowerShell blocks virtual-environment activation:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

On Windows, starting from source also triggers the standard UAC elevation request.

## Safe testing

Use the official, harmless [EICAR anti-malware test file](https://www.eicar.org/download-anti-malware-testfile/) to verify signature detection and the confirmation-to-quarantine workflow.

**Never download, create, or execute real malware to test DARKGUARD.** Follow the EICAR website's safety instructions and keep Microsoft Defender enabled.

## Security model and known limitations

- DARKGUARD is an experimental MVP, not a replacement for a professional antivirus.
- Detection coverage is currently limited to EICAR and simple heuristics.
- A heuristic **SUSPICIOUS** result is not a confirmed malware verdict.
- The app asks before quarantining items classified as **THREAT** by its current signature rules.
- Permanent deletion is a separate manual action from the Quarantine page.
- There is no comprehensive malware signature database, cloud reputation service, automatic signature-update service, kernel driver, boot-time scan, or complete real-time protection.
- The folder watcher is experimental and is not a security boundary.
- Process information is read-only.
- The application has not undergone an independent security audit or antivirus certification.

Keep Microsoft Defender real-time protection and Windows Firewall enabled. Do not run unknown files simply because DARKGUARD reports no findings.

## Development and tests

Install dependencies and run the automated test suite:

```powershell
python -m pip install -r requirements.txt
python -m pip install pytest
python -m pytest -q
```

GitHub Actions runs automated tests and builds the Windows application and Inno Setup installer.

### Project structure

| Path | Purpose |
| --- | --- |
| `main.py` | Application entry point and Windows elevation request |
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

Planned work for future versions:
- Broader, carefully validated detection coverage.
- Improved scan reliability and handling of protected/system locations.
- Safer quarantine recovery and integrity checks.
- Better watcher event handling and duplicate-notification suppression.
- More detailed scan reports and explanations.
- UI polish, localization, and release packaging improvements.

## Bug reports and contributions

Report bugs and suggest features through [GitHub Issues](https://github.com/DMacYT/DARKGUARD/issues).

When reporting a bug, include your Windows version, DARKGUARD version, steps to reproduce, and relevant logs. **Do not upload malware samples, passwords, personal documents, or other sensitive files.**

## License

DARKGUARD is released under the [MIT License](LICENSE).
