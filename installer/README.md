# DARKGUARD Windows installer

The installer is built with Inno Setup 6 by GitHub Actions.

- The user can edit the destination path on the destination page.
- Inno Setup creates the selected DARKGUARD directory automatically.
- Default destination: `C:\Program Files\DARKGUARD`.
- Desktop and Start menu shortcuts are selectable.
- The app can be launched after setup.
- Uninstall removes the installed application folder; user data in LocalAppData is intentionally preserved.

To compile locally, install Inno Setup 6, build the PyInstaller onedir app, generate assets with `python tools/generate_brand_assets.py`, then run:

```powershell
& "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" /DAppVersion=0.1.0 installer\DARKGUARD.iss
```
