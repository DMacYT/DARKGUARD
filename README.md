# DARKGUARD

**A lightweight, local-first Windows security utility.**

DARKGUARD is an experimental desktop application for scanning files, reviewing running processes, monitoring selected folders, and safely handling detected items. This is an **early alpha release (v0.2.0)**.

> [!WARNING]
> DARKGUARD is **not a certified antivirus**. On Windows, its scanner now invokes Microsoft Defender for custom scans and also runs DARKGUARD's own limited checks. Keep Defender real-time protection and Windows Firewall enabled. A clean scan does not guarantee that a PC is malware-free.

[![Build DARKGUARD](https://github.com/DMacYT/DARKGUARD/actions/workflows/build.yml/badge.svg?branch=main)](https://github.com/DMacYT/DARKGUARD/actions/workflows/build.yml)

## Release information

| Item | Details |
| --- | --- |
| Version | **0.2.0 Alpha** |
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
- Microsoft Defender custom scan integration on Windows, using Defender's installed security intelligence.
- Defender custom scans use `-DisableRemediation`, so DARKGUARD does not ask Defender to automatically remediate during this custom scan; Defender's own real-time protection remains separate.
- Clear reporting of Defender scan status/output, local findings, skipped files, and scan errors.

### Threat handling and quarantine
- When a scan finds an item matching a **currently implemented threat signature**, DARKGUARD asks for your permission before moving it into quarantine.
- Only findings marked **THREAT** are included in this confirmation.
- Findings marked **SUSPICIOUS** are reported for manual review and are never automatically quarantined.
- Quarantine isolates files from their original locations.
- Restore files from quarantine or permanently delete quarantined items through a separate, explicit action.
- Quarantine data is stored locally in `%LOCALAPPDATA%\DARKGUARD\Quarantine`.

**Important:** DARKGUARD's own confirmed-threat signature remains EICAR, a harmless antivirus test pattern. On Windows, the additional Microsoft Defender scan supplies the broader signature-based detection. Defender must be installed, enabled, and have up-to-date security intelligence. If Defender is unavailable, DARKGUARD falls back to its limited local rules and clearly reports that limitation. A Defender exit code indicating a detection can also indicate a scan error or required user action; review Windows Security > Protection history.

### Administrator access
- On Windows, DARKGUARD requests administrator privileges at startup using the standard Windows UAC prompt.
- If permission is denied or elevation fails, the application does not continue without the required privileges.
- DARKGUARD does not bypass UAC or elevate silently.

### Process Explorer
- Live process table with PID, CPU usage, RAM, user, status, thread count, executable path, and available GPU memory.
- Search by process name, PID, user, or executable path; sort columns and filter review flags, high CPU, high RAM, or GPU-memory users.
- Select a process to inspect its executable path and command line; double-click or use the context menu to open its file location.
- Explicitly confirmed actions to end, suspend, or resume a process. Core Windows processes and DARKGUARD itself are blocked from these controls; Windows access restrictions still apply.
- Red highlighting means **REVIEW**: a limited heuristic noticed an unusual executable location or double extension. It is not a malware verdict and can produce false positives.
- NVIDIA GPU telemetry is best-effort: total GPU utilization and per-process VRAM are shown only when a compatible `nvidia-smi` installation exposes them. Per-process GPU utilization is not claimed.

### Startup Manager
- Lists Windows registry Run/RunOnce entries and per-user/all-users Startup folder items.
- Registry Run entries can be disabled after confirmation; DARKGUARD stores a local backup and offers restoration.
- Startup folder shortcuts are currently inspection-only. The Autoruns Manager also inventories enabled scheduled tasks and automatic services; it does not disable tasks, services, or drivers.

### Network Monitor
- Lists visible TCP/UDP endpoints, local and remote addresses, connection states, owning process and PID.
- Optional process termination requires confirmation and ends the entire process, not only the selected connection.
- Connection visibility depends on Windows permissions and process access.

### System Monitor
- Live CPU, RAM, system-drive usage, and cumulative network byte counters.
- Rolling CPU/RAM history chart.
- Temperature sensors are not yet exposed reliably on all Windows hardware and are not presented as fabricated values.

### Security Center
- Reads Microsoft Defender antivirus, service, real-time protection and signature-update status where the Windows PowerShell Defender module is available.
- Inspects Authenticode signatures for a user-selected executable or DLL without executing the file.
- An unsigned file is not automatically malicious; a valid signature does not guarantee safety.

### Threat Intelligence
- Optional VirusTotal hash lookup. DARKGUARD calculates SHA-256 locally and sends only the hash plus API request metadata; it never uploads the selected file.
- API key is entered per lookup or supplied through the `DARKGUARD_VT_API_KEY` environment variable. It is not saved by the application.
- Community detection counts are advisory and can be incomplete, stale, or false positive.

### Process Tree and DLL Inspector
- Displays parent/child process relationships, executable paths, command lines, and status.
- Best-effort loaded module/DLL listing through process memory maps. Protected processes and Windows permissions can limit visibility.

### DNS Monitor
- Displays a snapshot of the Windows DNS client cache.
- This is not packet capture, per-process DNS attribution, or live network interception.

### Scheduled Scans
- In-app recurring scan schedule with 6, 12, 24, 48, or 168 hour intervals.
- The application must remain running. No hidden scheduled task or background service is created.

### Ransomware-like Activity Alerts
- Folder watcher warns about bursts of file changes and suspicious file activity.
- This is a heuristic alert only; bulk software updates, extraction, sync, and legitimate editing can trigger it. DARKGUARD does not automatically kill processes or alter files.

### Security Reports
- Exports local activity history to a self-contained HTML report. Review the report before sharing because it can contain local paths and process details.

### Updates
- Checks the public GitHub Releases endpoint and lists available installer assets.
- Download and installation remain manual; the checker does not silently replace application files.

### Activity history
- Local event history for scans and response actions.
- Search and filter recorded activity.

### Experimental folder watcher
- Optional monitoring for file creation, modification, and move events in a selected folder.
- Uses the Watchdog library.
- Best-effort notifications only: it waits for common file writes to settle and uses local rules; changed executable files also receive a best-effort Microsoft Defender custom scan.\n- It is not a kernel filesystem filter, cannot guarantee that every write is observed, and does not replace Defender real-time protection.

## Download and install

1. Open the [DARKGUARD Releases](https://github.com/DMacYT/DARKGUARD/releases) page.
2. Select the latest release.
3. Under **Assets**, download the Windows installer: `DARKGUARD-Setup-0.2.0.exe`.
4. Run the installer and follow the setup instructions.
5. Launch DARKGUARD and approve the Windows UAC prompt to start with administrator privileges.

**Note:** Download the installer from the release's **Assets** section. GitHub Actions is used for automated builds and testing; it is not the user-facing release download page.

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
- DARKGUARD's built-in detection coverage is limited to EICAR and simple heuristics; the Windows scan additionally relies on Microsoft Defender.
- A heuristic **SUSPICIOUS** result is not a confirmed malware verdict.
- The app asks before quarantining items classified as **THREAT** by its current signature rules.
- Permanent deletion is a separate manual action from the Quarantine page.
- DARKGUARD does not ship its own comprehensive malware database, kernel driver, boot-time scan, or complete real-time protection. Optional VirusTotal hash lookups are a reputation service, not a local detection engine. Defender updates and its own protection settings are managed by Windows.
- The folder watcher is experimental and is not a security boundary. Ransomware-like change-burst alerts are heuristics and do not establish that ransomware is present.
- Process inspection includes confirmed end/suspend/resume actions; core Windows process protections are conservative and cannot guarantee that every critical process is blocked.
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
| `darkguard/engine.py` | Local file inspection and detection rules |
| `darkguard/defender.py` | Microsoft Defender custom-scan integration |
| `darkguard/quarantine.py` | Quarantine, restore, and delete operations |
| `darkguard/history.py` | Local activity history |
| `darkguard/monitor.py` | Experimental folder watcher |
| `darkguard/system_info.py` | System metrics and process information |
| `darkguard/startup.py` | Startup inventory and reversible registry Run changes |
| `darkguard/network.py` | Per-process network connection inventory |
| `darkguard/security.py` | Defender health and Authenticode signature checks |\n| `darkguard/threat_intel.py` | Optional VirusTotal SHA-256 reputation lookups |\n| `darkguard/process_tools.py` | Process tree and loaded module inventory |\n| `darkguard/dns_monitor.py` | Windows DNS cache inventory |\n| `darkguard/scheduler.py` | In-app recurring scan schedule |\n| `darkguard/reports.py` | HTML activity report export |\n| `darkguard/updater.py` | GitHub release checker |\n| `darkguard/advanced_tools.py` | Read-only scheduled task, service, browser extension, USB and firewall inventories |\n| `darkguard/file_tools.py` | Large-file and SHA-256 duplicate analysis |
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
