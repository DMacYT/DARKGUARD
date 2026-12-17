from pathlib import Path

from darkguard import advanced_tools, file_tools


def test_file_analyzer_finds_large_and_exact_duplicates(tmp_path):
    first = tmp_path / "one.bin"
    second = tmp_path / "two.bin"
    payload = b"identical-content" * 32
    first.write_bytes(payload)
    second.write_bytes(payload)
    large = tmp_path / "large.bin"
    large.write_bytes(b"x" * 2048)

    result = file_tools.analyze_folder(tmp_path, min_size=1024)

    assert result["files_scanned"] == 3
    assert any(row["path"] == str(large) for row in result["large_files"])
    assert any(set(group["paths"]) == {str(first), str(second)} for group in result["duplicates"])


def test_file_analyzer_rejects_missing_folder(tmp_path):
    try:
        file_tools.analyze_folder(tmp_path / "missing")
    except ValueError as exc:
        assert "existing folder" in str(exc)
    else:
        raise AssertionError("Expected ValueError")


def test_browser_extension_inventory_is_list():
    assert isinstance(advanced_tools.browser_extensions(), list)


def test_advanced_powershell_inventory_is_graceful_off_windows(monkeypatch):
    monkeypatch.setattr(advanced_tools.os, "name", "posix")
    assert advanced_tools.scheduled_tasks() == ([], "Windows only")
    assert advanced_tools.services() == ([], "Windows only")
    assert advanced_tools.firewall_profiles() == ([], "Windows only")
    assert advanced_tools.usb_devices() == ([], "Windows only")
