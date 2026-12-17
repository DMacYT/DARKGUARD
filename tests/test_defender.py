from pathlib import Path
from types import SimpleNamespace

from darkguard import defender


def test_defender_unavailable_off_windows(tmp_path, monkeypatch):
    monkeypatch.setattr(defender, "_is_windows", lambda: False)
    result = defender.scan_with_defender(tmp_path)
    assert result["status"] == "unavailable"


def test_defender_custom_scan_uses_no_remediation(tmp_path, monkeypatch):
    target = tmp_path / "sample folder"
    target.mkdir()
    scanner = tmp_path / "MpCmdRun.exe"
    scanner.write_text("placeholder", encoding="utf-8")
    monkeypatch.setattr(defender, "_is_windows", lambda: True)
    monkeypatch.setattr(defender, "find_mpcmdrun", lambda: scanner)

    captured = {}

    def fake_run(command, **kwargs):
        captured["command"] = command
        captured["kwargs"] = kwargs
        return SimpleNamespace(returncode=0, stdout="Scan completed", stderr="")

    monkeypatch.setattr(defender.subprocess, "run", fake_run)
    result = defender.scan_with_defender(target)

    assert result["status"] == "completed"
    assert "-DisableRemediation" in captured["command"]
    assert captured["command"][-1] == "-DisableRemediation"
    assert str(target.resolve()) in captured["command"]
    assert captured["kwargs"]["shell"] is False if "shell" in captured["kwargs"] else True


def test_defender_exit_code_two_requires_review(tmp_path, monkeypatch):
    target = tmp_path / "sample.bin"
    target.write_bytes(b"sample")
    scanner = tmp_path / "MpCmdRun.exe"
    scanner.write_text("placeholder", encoding="utf-8")
    monkeypatch.setattr(defender.os, "name", "nt")
    monkeypatch.setattr(defender, "find_mpcmdrun", lambda: scanner)
    monkeypatch.setattr(
        defender.subprocess,
        "run",
        lambda *args, **kwargs: SimpleNamespace(returncode=2, stdout="Threat or scan error", stderr=""),
    )

    result = defender.scan_with_defender(target)
    assert result["status"] == "review"
    assert "Threat or scan error" in result["output"]
