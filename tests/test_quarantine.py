from pathlib import Path

import pytest

from darkguard import quarantine


def test_quarantine_and_restore_round_trip(tmp_path: Path, monkeypatch):
    root = tmp_path / "quarantine"
    monkeypatch.setattr(quarantine, "ROOT", root)
    monkeypatch.setattr(quarantine, "DATA", root / "index.json")
    original = tmp_path / "sample.txt"
    original.write_text("safe test content", encoding="utf-8")

    item = quarantine.quarantine_file(original)
    assert not original.exists()
    assert Path(item["stored_path"]).exists()

    restored = quarantine.restore_file(item["id"])
    assert restored == original
    assert original.read_text(encoding="utf-8") == "safe test content"
    assert quarantine.list_items() == []


def test_restore_refuses_to_overwrite_existing_file(tmp_path: Path, monkeypatch):
    root = tmp_path / "quarantine"
    monkeypatch.setattr(quarantine, "ROOT", root)
    monkeypatch.setattr(quarantine, "DATA", root / "index.json")
    original = tmp_path / "sample.txt"
    original.write_text("first", encoding="utf-8")
    item = quarantine.quarantine_file(original)
    original.write_text("replacement", encoding="utf-8")

    with pytest.raises(FileExistsError):
        quarantine.restore_file(item["id"])
    assert original.read_text(encoding="utf-8") == "replacement"
